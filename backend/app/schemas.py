"""Pydantic schemas for request/response validation."""
from datetime import datetime

from pydantic import BaseModel, Field


# ---------- Wallet scan ----------
class WalletScanRequest(BaseModel):
    chain: str = Field(..., description="btc | eth | polygon | arbitrum | base | sol | tron")
    address: str = Field(..., min_length=20, max_length=128)


class RiskBreakdown(BaseModel):
    score: float = Field(..., ge=0, le=100)
    band: str
    factors: dict


class SanctionResult(BaseModel):
    sanctioned: bool
    entity: str | None = None
    source: str = "OFAC SDN"


class WalletScanResponse(BaseModel):
    id: int
    chain: str
    address: str
    balance: float
    tx_count: int
    risk: RiskBreakdown
    sanction: SanctionResult
    created_at: datetime


# ---------- Fiat scan ----------
class FiatRowResult(BaseModel):
    index: int
    risk_score: float
    band: str
    is_outlier: bool


class FiatScanResponse(BaseModel):
    id: int
    row_count: int
    flagged_count: int
    high_risk_count: int
    method: str
    rows: list[FiatRowResult]
    created_at: datetime


# ---------- Sanctions ----------
class SanctionCheckResponse(BaseModel):
    address: str
    sanctioned: bool
    entity: str | None = None
    source: str = "OFAC SDN"
    list_updated: str | None = None


class SanctionRefreshResponse(BaseModel):
    status: str
    addresses_loaded: int
    list_updated: str | None = None


# ---------- Reports ----------
class ReportResponse(BaseModel):
    id: int
    scan_type: str
    target: str
    verdict: str
    integrity_hash: str
    created_at: datetime


class VerifyResponse(BaseModel):
    valid: bool
    report: ReportResponse | None = None
    detail: str
