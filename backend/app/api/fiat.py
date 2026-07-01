"""POST /scan/fiat — upload CSV/XLSX and run anomaly detection."""
from __future__ import annotations

import io
import logging

import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.anomaly import detect_anomalies
from app.database import get_db
from app.models import FiatScan
from app.schemas import FiatRowResult, FiatScanResponse

log = logging.getLogger("g-filid.api.fiat")
router = APIRouter(prefix="/scan", tags=["fiat"])


@router.post("/fiat", response_model=FiatScanResponse)
async def post_scan_fiat(file: UploadFile = File(...), db: Session = Depends(get_db)):
    raw = await file.read()
    name = (file.filename or "").lower()

    try:
        if name.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(raw))
        elif name.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(raw))
        else:
            raise HTTPException(status.HTTP_400_BAD_REQUEST,
                                "Unsupported file type (use .csv or .xlsx)")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Could not read file: {e}")

    if len(df) < 2:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "File has too few rows to analyse.")

    scored, summary = detect_anomalies(df)

    record = FiatScan(
        row_count=summary["total"],
        flagged_count=summary["flagged_count"],
        high_risk_count=summary["high_risk_count"],
        method=summary["method"],
        summary=summary,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    rows = []
    if "Risk_Score" in scored.columns:
        top = scored.sort_values("Risk_Score", ascending=False).head(100)
        for idx, row in top.iterrows():
            rows.append(FiatRowResult(
                index=int(idx),
                risk_score=float(row["Risk_Score"]),
                band=("CRITICAL" if row["Risk_Score"] >= 0.8
                      else "HIGH" if row["Risk_Score"] >= 0.6
                      else "ELEVATED" if row["Risk_Score"] >= 0.35
                      else "LOW"),
                is_outlier=bool(row.get("Is_Outlier", False)) if "Is_Outlier" in row else False,
            ))

    return FiatScanResponse(
        id=record.id,
        row_count=record.row_count,
        flagged_count=record.flagged_count,
        high_risk_count=record.high_risk_count,
        method=record.method,
        rows=rows,
        created_at=record.created_at,
    )
