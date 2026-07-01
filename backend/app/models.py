"""SQLAlchemy ORM models."""
from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def _now() -> datetime:
    return datetime.now(timezone.utc)


class WalletScan(Base):
    """A single wallet scan result."""
    __tablename__ = "wallet_scans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now, index=True)

    chain: Mapped[str] = mapped_column(String(16), index=True)
    address: Mapped[str] = mapped_column(String(128), index=True)

    balance: Mapped[float] = mapped_column(Float, default=0.0)
    tx_count: Mapped[int] = mapped_column(Integer, default=0)

    risk_score: Mapped[float] = mapped_column(Float, default=0.0)        # 0..100
    risk_band: Mapped[str] = mapped_column(String(16), default="LOW")
    risk_factors: Mapped[dict] = mapped_column(JSON, default=dict)       # explainable

    sanctioned: Mapped[bool] = mapped_column(default=False, index=True)
    sanction_entity: Mapped[str | None] = mapped_column(String(256), nullable=True)

    raw: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class FiatScan(Base):
    """A bulk fiat-dataset anomaly scan."""
    __tablename__ = "fiat_scans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now, index=True)

    row_count: Mapped[int] = mapped_column(Integer, default=0)
    flagged_count: Mapped[int] = mapped_column(Integer, default=0)
    high_risk_count: Mapped[int] = mapped_column(Integer, default=0)
    method: Mapped[str] = mapped_column(String(64), default="heuristic")
    summary: Mapped[dict] = mapped_column(JSON, default=dict)


class Report(Base):
    """A generated PDF report with a reproducible integrity hash."""
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now, index=True)

    scan_type: Mapped[str] = mapped_column(String(16))          # 'wallet' | 'fiat'
    target: Mapped[str] = mapped_column(String(256))
    verdict: Mapped[str] = mapped_column(String(32))
    integrity_hash: Mapped[str] = mapped_column(String(64), index=True)
    payload: Mapped[str] = mapped_column(Text, default="")       # JSON string fed into hash
