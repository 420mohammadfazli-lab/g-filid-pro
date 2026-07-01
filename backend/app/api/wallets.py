"""POST /scan/wallet — scan a wallet across BTC/EVM/SOL/TRON."""
from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import WalletScanRequest, WalletScanResponse
from app.services.wallet_scan import (
    ChainUnavailableError,
    InvalidAddressError,
    scan_wallet,
)

log = logging.getLogger("g-filid.api.wallets")
router = APIRouter(prefix="/scan", tags=["wallets"])


@router.post("/wallet", response_model=WalletScanResponse)
def post_scan_wallet(req: WalletScanRequest, db: Session = Depends(get_db)):
    try:
        scan = scan_wallet(db, req.chain, req.address)
    except InvalidAddressError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e))
    except ChainUnavailableError as e:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, str(e))
    except Exception as e:
        log.exception("scan_wallet failed")
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, f"scan failed: {e}")

    return WalletScanResponse(
        id=scan.id,
        chain=scan.chain,
        address=scan.address,
        balance=scan.balance,
        tx_count=scan.tx_count,
        risk={"score": scan.risk_score, "band": scan.risk_band, "factors": scan.risk_factors},
        sanction={
            "sanctioned": scan.sanctioned,
            "entity": scan.sanction_entity,
            "source": "OFAC SDN",
        },
        created_at=scan.created_at,
    )
