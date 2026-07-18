"""SQLAlchemy 2.0 declarative models for the enterprise database.

Schema relationships:
    departments ←── employees ──→ payroll
    departments ←── contracts  ←── vendors
    contracts   ──→ purchase_orders ──→ invoices
    employees   ──→ purchase_orders (requested_by, approved_by)

All monetary columns use Numeric(15, 2) for precision.
Enums are defined as Python str enums for JSON-serialisable values.
"""

from __future__ import annotations

import enum
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


# ═══════════════════════════════════════════════════════════════════════════
# Base
# ═══════════════════════════════════════════════════════════════════════════


class Base(DeclarativeBase):
    """Base class for all ORM models."""

    pass


# ═══════════════════════════════════════════════════════════════════════════
# Enums
# ═══════════════════════════════════════════════════════════════════════════


class RoleLevel(str, enum.Enum):
    """Employee seniority level — maps directly to RBAC role scoping."""

    junior = "junior"
    senior = "senior"
    manager = "manager"
    director = "director"


class ContractStatus(str, enum.Enum):
    """Lifecycle status of a procurement contract."""

    draft = "draft"
    active = "active"
    completed = "completed"
    terminated = "terminated"


class ContractType(str, enum.Enum):
    """Pricing model for a contract."""

    fixed_price = "fixed_price"
    time_and_materials = "time_and_materials"
    framework = "framework"


class POStatus(str, enum.Enum):
    """Lifecycle status of a purchase order."""

    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    fulfilled = "fulfilled"


class InvoiceStatus(str, enum.Enum):
    """Payment status of an invoice."""

    pending = "pending"
    paid = "paid"
    overdue = "overdue"
    disputed = "disputed"


# ═══════════════════════════════════════════════════════════════════════════
# Models
# ═══════════════════════════════════════════════════════════════════════════


class Department(Base):
    """Organisational unit — root entity in the schema hierarchy."""

    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    code: Mapped[str] = mapped_column(String(10), unique=True, nullable=False)
    budget: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    employees: Mapped[list[Employee]] = relationship(back_populates="department")
    contracts: Mapped[list[Contract]] = relationship(back_populates="department")
    purchase_orders: Mapped[list[PurchaseOrder]] = relationship(back_populates="department")

    def __repr__(self) -> str:
        return f"<Department(id={self.id}, name='{self.name}', code='{self.code}')>"


class Employee(Base):
    """Staff member — linked to a department with a seniority-based role level."""

    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"), nullable=False)
    role_level: Mapped[RoleLevel] = mapped_column(Enum(RoleLevel), nullable=False)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    hire_date: Mapped[date] = mapped_column(Date, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    department: Mapped[Department] = relationship(back_populates="employees")
    payroll_records: Mapped[list[Payroll]] = relationship(back_populates="employee")
    requested_orders: Mapped[list[PurchaseOrder]] = relationship(
        back_populates="requester",
        foreign_keys="PurchaseOrder.requested_by",
    )
    approved_orders: Mapped[list[PurchaseOrder]] = relationship(
        back_populates="approver",
        foreign_keys="PurchaseOrder.approved_by",
    )

    def __repr__(self) -> str:
        return (
            f"<Employee(id={self.id}, name='{self.first_name} {self.last_name}', "
            f"role={self.role_level.value})>"
        )


class Payroll(Base):
    """Monthly salary record for an employee — the most sensitive table."""

    __tablename__ = "payroll"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"), nullable=False)
    pay_period_start: Mapped[date] = mapped_column(Date, nullable=False)
    pay_period_end: Mapped[date] = mapped_column(Date, nullable=False)
    base_salary: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    overtime_hours: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=0)
    overtime_pay: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0)
    deductions: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0)
    net_pay: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    employee: Mapped[Employee] = relationship(back_populates="payroll_records")

    def __repr__(self) -> str:
        return (
            f"<Payroll(id={self.id}, employee_id={self.employee_id}, "
            f"period={self.pay_period_start})>"
        )


class Vendor(Base):
    """External supplier / service provider."""

    __tablename__ = "vendors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    contact_email: Mapped[str | None] = mapped_column(String(150), nullable=True)
    contact_phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    rating: Mapped[Decimal | None] = mapped_column(Numeric(3, 2), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    contracts: Mapped[list[Contract]] = relationship(back_populates="vendor")
    purchase_orders: Mapped[list[PurchaseOrder]] = relationship(back_populates="vendor")
    invoices: Mapped[list[Invoice]] = relationship(back_populates="vendor")

    def __repr__(self) -> str:
        return f"<Vendor(id={self.id}, name='{self.name}', category='{self.category}')>"


class Contract(Base):
    """Procurement contract linking a vendor to a department."""

    __tablename__ = "contracts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    contract_number: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    vendor_id: Mapped[int] = mapped_column(ForeignKey("vendors.id"), nullable=False)
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    value: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[ContractStatus] = mapped_column(
        Enum(ContractStatus), default=ContractStatus.draft
    )
    contract_type: Mapped[ContractType] = mapped_column(Enum(ContractType), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    vendor: Mapped[Vendor] = relationship(back_populates="contracts")
    department: Mapped[Department] = relationship(back_populates="contracts")
    purchase_orders: Mapped[list[PurchaseOrder]] = relationship(back_populates="contract")

    def __repr__(self) -> str:
        return (
            f"<Contract(id={self.id}, number='{self.contract_number}', "
            f"vendor_id={self.vendor_id})>"
        )


class PurchaseOrder(Base):
    """Purchase order raised against a contract — links to the requesting employee."""

    __tablename__ = "purchase_orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    po_number: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    contract_id: Mapped[int] = mapped_column(ForeignKey("contracts.id"), nullable=False)
    vendor_id: Mapped[int] = mapped_column(ForeignKey("vendors.id"), nullable=False)
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"), nullable=False)
    requested_by: Mapped[int] = mapped_column(ForeignKey("employees.id"), nullable=False)
    approved_by: Mapped[int | None] = mapped_column(ForeignKey("employees.id"), nullable=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[POStatus] = mapped_column(Enum(POStatus), default=POStatus.pending)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    contract: Mapped[Contract] = relationship(back_populates="purchase_orders")
    vendor: Mapped[Vendor] = relationship(back_populates="purchase_orders")
    department: Mapped[Department] = relationship(back_populates="purchase_orders")
    requester: Mapped[Employee] = relationship(
        back_populates="requested_orders", foreign_keys=[requested_by]
    )
    approver: Mapped[Employee | None] = relationship(
        back_populates="approved_orders", foreign_keys=[approved_by]
    )
    invoices: Mapped[list[Invoice]] = relationship(back_populates="purchase_order")

    def __repr__(self) -> str:
        return (
            f"<PurchaseOrder(id={self.id}, number='{self.po_number}', "
            f"amount={self.amount})>"
        )


class Invoice(Base):
    """Invoice raised by a vendor against a purchase order."""

    __tablename__ = "invoices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    invoice_number: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    purchase_order_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_orders.id"), nullable=False
    )
    vendor_id: Mapped[int] = mapped_column(ForeignKey("vendors.id"), nullable=False)
    amount_due: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    amount_paid: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0)
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    paid_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[InvoiceStatus] = mapped_column(
        Enum(InvoiceStatus), default=InvoiceStatus.pending
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    purchase_order: Mapped[PurchaseOrder] = relationship(back_populates="invoices")
    vendor: Mapped[Vendor] = relationship(back_populates="invoices")

    def __repr__(self) -> str:
        return (
            f"<Invoice(id={self.id}, number='{self.invoice_number}', "
            f"status={self.status.value})>"
        )
