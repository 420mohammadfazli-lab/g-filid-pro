"""Report endpoints: generate PDF + verify integrity hash."""
from __future__ import annotations

import json
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Report, WalletScan
from app.reports.pdf import build_wallet_report, render_pdf
from app.schemas import ReportResponse, VerifyResponse

log = logging.getLogger("g-filid.api.reports")
router = APIRouter(prefix="/reports", tags=["reports"])


def _to_response(r: Report) -> ReportResponse:
    return ReportResponse(
        id=r.id,
        scan_type=r.scan_type,
        target=r.target,
        verdict=r.verdict,
        integrity_hash=r.integrity_hash,
        created_at=r.created_at,
    )


@router.post("/wallet/{scan_id}", response_model=ReportResponse)
def create_wallet_report(scan_id: int, db: Session = Depends(get_db)):
    scan = db.get(WalletScan, scan_id)
    if not scan:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "scan not found")
    report = build_wallet_report(db, scan)
    return _to_response(report)


@router.get("/{report_id}", response_model=ReportResponse)
def get_report(report_id: int, db: Session = Depends(get_db)):
    report = db.get(Report, report_id)
    if not report:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "report not found")
    return _to_response(report)


@router.get("/{report_id}/pdf")
def download_pdf(report_id: int, db: Session = Depends(get_db)):
    report = db.get(Report, report_id)
    if not report:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "report not found")
    pdf_bytes = render_pdf(report)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=G-FILID-Report-{report.id}.pdf"},
    )


@router.get("/verify/{hash_or_id}", response_model=VerifyResponse)
def verify(hash_or_id: str, db: Session = Depends(get_db)):
    """Verify a report by its integrity hash or numeric id."""
    report = None
    if hash_or_id.isdigit():
        report = db.get(Report, int(hash_or_id))
    if not report:
        report = (
            db.query(Report)
            .filter(Report.integrity_hash == hash_or_id)
            .first()
        )

    if not report:
        return VerifyResponse(valid=False, detail="No matching report in the ledger.")

    # Re-hash the stored payload to confirm it still matches (tamper detection).
    import hashlib
    blob = report.payload.encode("utf-8")
    recomputed = hashlib.sha256(
        json.dumps(json.loads(report.payload), sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    if recomputed != report.integrity_hash:
        return VerifyResponse(
            valid=False, detail="Hash mismatch — record may have been tampered with."
        )

    return VerifyResponse(valid=True, report=_to_response(report), detail="Integrity confirmed.")
