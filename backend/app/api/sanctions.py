"""Sanctions endpoints: refresh the OFAC feed + check an address."""
from __future__ import annotations

from fastapi import APIRouter

from app.core.sanctions import sanctions
from app.schemas import SanctionCheckResponse, SanctionRefreshResponse

router = APIRouter(prefix="/sanctions", tags=["sanctions"])


@router.get("/refresh", response_model=SanctionRefreshResponse)
def refresh(force: bool = False):
    count = sanctions.refresh(force=force)
    stats = sanctions.stats()
    return SanctionRefreshResponse(
        status="ok" if count > 0 else "empty",
        addresses_loaded=count,
        list_updated=stats["list_updated"],
    )


@router.get("/stats")
def stats():
    return sanctions.stats()


@router.get("/check/{address}", response_model=SanctionCheckResponse)
def check(address: str):
    result = sanctions.check(address)
    return SanctionCheckResponse(
        address=address,
        sanctioned=result["sanctioned"],
        entity=result.get("entity"),
        source=result.get("source", "OFAC SDN"),
        list_updated=result.get("list_updated"),
    )
