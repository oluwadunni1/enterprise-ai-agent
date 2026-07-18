"""Database engine and session factory.

Provides role-scoped connection helpers so the MCP server and
LangGraph nodes can operate under the correct Postgres role:

    - get_engine()  → shared SQLAlchemy engine (singleton)
    - get_session() → context-managed session with optional SET ROLE + RLS context
    - get_session_factory() → raw sessionmaker for admin operations

Usage:
    from core.db.session import get_session

    # Role-scoped query (manager can only see their department's data)
    with get_session(role="manager", department_id=3) as session:
        results = session.execute(text("SELECT * FROM contracts")).fetchall()

    # Admin / migration / seeding (no role restriction)
    with get_session() as session:
        session.execute(text("SELECT count(*) FROM employees"))
"""

from __future__ import annotations

import logging
from collections.abc import Generator
from contextlib import contextmanager

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from config.settings import settings

logger = logging.getLogger("core.db")

# Valid application roles that map to Postgres roles created by the seeder
VALID_ROLES = frozenset({"app_admin", "manager", "junior_staff", "compliance_officer"})

# ── Singleton engine ─────────────────────────────────────────────────────

_engine: Engine | None = None


def get_engine() -> Engine:
    """Return the shared SQLAlchemy engine, creating it on first call.

    Uses connection pooling with pre-ping to handle dropped connections.
    SQL echo is enabled in development mode for debugging.
    """
    global _engine
    if _engine is None:
        _engine = create_engine(
            settings.database_url,
            pool_size=5,
            max_overflow=10,
            pool_pre_ping=True,
            echo=(settings.app_env == "development"),
        )
        # Log the host/db only — never log credentials
        safe_url = settings.database_url.split("@")[-1] if "@" in settings.database_url else "***"
        logger.info("Database engine created → %s", safe_url)
    return _engine


def get_session_factory() -> sessionmaker[Session]:
    """Return a sessionmaker bound to the shared engine.

    Use this for admin operations (migrations, seeding) where
    you don't need role scoping.
    """
    return sessionmaker(bind=get_engine(), expire_on_commit=False)


# ── Role-scoped session ─────────────────────────────────────────────────


@contextmanager
def get_session(
    role: str | None = None,
    department_id: int | None = None,
) -> Generator[Session, None, None]:
    """Yield a database session, optionally scoped to a Postgres role.

    Args:
        role: Postgres role to SET ROLE to (e.g. "manager", "junior_staff").
              If None, uses the default superuser connection (for admin ops).
        department_id: Department ID for RLS filtering via the custom
                       GUC variable ``app.department_id``. Only meaningful
                       for roles with department-scoped RLS policies.

    Raises:
        ValueError: If the role is not in VALID_ROLES.

    Example:
        with get_session(role="manager", department_id=3) as session:
            rows = session.execute(text("SELECT * FROM contracts")).fetchall()
    """
    factory = get_session_factory()
    session = factory()

    try:
        # Set Postgres role for this session
        if role is not None:
            if role not in VALID_ROLES:
                raise ValueError(
                    f"Invalid role '{role}'. Must be one of: {sorted(VALID_ROLES)}"
                )
            session.execute(text(f"SET ROLE {role}"))
            logger.info("Session role set → %s", role)

        # Set department context for RLS policies
        if department_id is not None:
            session.execute(text(f"SET app.department_id = '{department_id}'"))
            logger.info("Session department_id set → %s", department_id)

        yield session
        session.commit()

    except Exception:
        session.rollback()
        raise

    finally:
        # Always reset role before returning connection to the pool
        if role is not None:
            try:
                session.execute(text("RESET ROLE"))
            except Exception:
                pass  # Connection may already be broken
        session.close()
