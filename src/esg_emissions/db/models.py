"""Modelli SQLAlchemy 2.0 — schema append-only per emissioni GHG.

Vincoli architetturali:
    - `emissions_consolidated`: append-only, trigger anti UPDATE/DELETE
    - Correzioni come nuova riga + `superseded_by`
    - Bitemporal: `valid_from` / `valid_to` + `tx_time`
    - Retention 10 anni minima (CSRD)

L'implementazione finale (trigger, RLS, indici, partitioning per anno)
verra' completata dal `data-engineer-agent`. Questo modulo definisce
solo gli ORM model.
"""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Literal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base declarative SQLAlchemy."""


Scope = Literal["1", "2_LB", "2_MB", "3"]


class EmissionFactor(Base):
    """Catalog emission factor versionato."""

    __tablename__ = "emission_factors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    factor_source: Mapped[str] = mapped_column(String(64), nullable=False)
    factor_version: Mapped[str] = mapped_column(String(32), nullable=False)
    factor_year: Mapped[int] = mapped_column(Integer, nullable=False)
    region: Mapped[str] = mapped_column(String(8), default="IT")
    fuel_or_material: Mapped[str] = mapped_column(String(128), nullable=False)
    unit_in: Mapped[str] = mapped_column(String(16), nullable=False)
    unit_out: Mapped[str] = mapped_column(String(16), default="kgCO2e")
    value: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    gwp_set: Mapped[str] = mapped_column(String(4), nullable=False)
    last_review_date: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        UniqueConstraint(
            "factor_source", "factor_version", "fuel_or_material", "region",
            name="uq_emission_factor",
        ),
        CheckConstraint("gwp_set IN ('AR4','AR5','AR6')", name="ck_gwp_set"),
        CheckConstraint("value >= 0", name="ck_factor_non_negative"),
    )


class EmissionRecord(Base):
    """Record di emissione consolidato — APPEND-ONLY.

    Modifiche sono solo `INSERT` di nuova riga con `superseded_by` puntatore.
    Trigger `deny_update_delete` impedisce UPDATE/DELETE a livello DB.
    """

    __tablename__ = "emissions_consolidated"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    facility_id: Mapped[str] = mapped_column(String(32), nullable=False)
    reporting_year: Mapped[int] = mapped_column(Integer, nullable=False)
    scope: Mapped[str] = mapped_column(String(8), nullable=False)
    category: Mapped[str | None] = mapped_column(String(64), nullable=True)
    subcategory: Mapped[str | None] = mapped_column(String(128), nullable=True)
    value_tco2e: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)

    # Tracciabilita' / audit trail (CSRD)
    factor_id: Mapped[int] = mapped_column(ForeignKey("emission_factors.id"))
    factor_source: Mapped[str] = mapped_column(String(64), nullable=False)
    factor_version: Mapped[str] = mapped_column(String(32), nullable=False)
    gwp_set: Mapped[str] = mapped_column(String(4), nullable=False)
    methodology: Mapped[str] = mapped_column(String(256), nullable=False)
    calc_timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    created_by: Mapped[str] = mapped_column(String(128), nullable=False)

    # Bitemporal
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    valid_to: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    superseded_by: Mapped[int | None] = mapped_column(
        ForeignKey("emissions_consolidated.id"), nullable=True
    )

    factor: Mapped[EmissionFactor] = relationship()

    __table_args__ = (
        UniqueConstraint(
            "facility_id", "reporting_year", "scope", "category", "subcategory",
            "valid_from", "factor_version",
            name="uq_emission_record_temporal",
        ),
        CheckConstraint(
            "scope IN ('1','2_LB','2_MB','3')", name="ck_scope_valid"
        ),
        CheckConstraint("value_tco2e >= 0", name="ck_value_non_negative"),
        CheckConstraint("gwp_set IN ('AR4','AR5','AR6')", name="ck_gwp_set_record"),
        Index("ix_emission_facility_year", "facility_id", "reporting_year"),
        Index("ix_emission_scope_year", "scope", "reporting_year"),
    )


class AuditLog(Base):
    """Audit log immutabile delle operazioni sul ledger emissioni."""

    __tablename__ = "audit_emissions_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[str] = mapped_column(String(128), nullable=False)
    action: Mapped[str] = mapped_column(String(32), nullable=False)
    record_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
    correlation_id: Mapped[str] = mapped_column(UUID(as_uuid=True), nullable=False)

    __table_args__ = (
        CheckConstraint(
            "action IN ('CREATE','SUPERSEDE','READ_EXPORT')", name="ck_audit_action"
        ),
        Index("ix_audit_user_time", "user_id", "timestamp"),
    )
