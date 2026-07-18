"""Reset the development environment — nuke DB, vector store, and logs.

Usage:
    uv run python scripts/reset_env.py
"""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    """Remove all generated data, vector store, and logs."""
    print("=" * 60)
    print("Resetting development environment...")
    print("=" * 60)

    targets = [
        ("Company profile", ROOT / "data" / "company_profile.json"),
        ("Vector store data", ROOT / "data" / "vectorstore"),
        ("Logs", ROOT / "logs"),
    ]

    for label, path in targets:
        if path.exists():
            if path.is_file():
                path.unlink()
            else:
                shutil.rmtree(path)
            print(f"  ✓ Removed: {label} ({path.relative_to(ROOT)})")
        else:
            print(f"  - Skipped: {label} (not found)")

    print("\n  Note: To reset Postgres, run:")
    print("    docker compose down -v && docker compose up -d")

    print("\n✅ Environment reset complete")


if __name__ == "__main__":
    main()
