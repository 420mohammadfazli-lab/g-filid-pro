"""PDF report generation with a reproducible integrity hash."""
from __future__ import annotations

import hashlib
import json
import logging
from datetime import datetime, timezone

from fpdf import FPDF
from sqlalchemy.orm import Session

from app.config import BASE_DIR
from app.models import Report

log = logging.getLogger("g-filid.reports")

LOGO_PATH = BASE_DIR / "logo.png"


def _integrity_hash(payload: dict) -> str:
    """Deterministic SHA-256 over a stable JSON serialization."""
    blob = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def build_wallet_report(db: Session, scan) -> Report:
    """Create a Report row + PDF bytes for a WalletScan."""
    payload = {
        "type": "wallet",
        "chain": scan.chain,
        "address": scan.address,
        "balance": scan.balance,
        "risk_score": scan.risk_score,
        "risk_band": scan.risk_band,
        "sanctioned": scan.sanctioned,
        "sanction_entity": scan.sanction_entity,
        "scan_id": scan.id,
    }
    h = _integrity_hash(payload)
    report = Report(
        scan_type="wallet",
        target=scan.address,
        verdict=scan.risk_band,
        integrity_hash=h,
        payload=json.dumps(payload, ensure_ascii=False),
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


def render_pdf(report: Report, extra: dict | None = None) -> bytes:
    """Render a Report to PDF bytes."""
    pdf = FPDF()
    pdf.add_page()

    if LOGO_PATH.exists():
        try:
            pdf.image(str(LOGO_PATH), 10, 8, 33)
        except Exception as e:
            log.warning("logo embed failed: %s", e)

    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(184, 134, 11)
    pdf.cell(0, 18, "G-FILID Pro - Forensic Analysis Report", ln=True, align="C")

    pdf.set_font("Helvetica", size=11)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(6)

    rows = [
        ("Report ID", str(report.id)),
        ("Generated", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")),
        ("Scan type", report.scan_type),
        ("Target", report.target),
        ("Verdict", report.verdict),
        ("Integrity hash", report.integrity_hash),
    ]
    if extra:
        for k, v in extra.items():
            rows.append((k, str(v)))

    for label, value in rows:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(50, 8, label + ":", border=0)
        pdf.set_font("Helvetica", size=10)
        pdf.multi_cell(0, 8, " " + value)

    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(90, 90, 90)
    pdf.multi_cell(
        0, 6,
        "This report records the output of the G-FILID Pro analytical engine. "
        "The verdict is an investigative lead produced by automated heuristics "
        "and is NOT a judicial determination or proof of wrongdoing. All findings "
        "must be corroborated by a qualified human analyst before any legal action."
    )

    return bytes(pdf.output())
