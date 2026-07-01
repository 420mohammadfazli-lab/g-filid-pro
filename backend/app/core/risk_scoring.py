"""Calibrated, explainable risk scoring.

Each factor returns a 0..1 contribution; the weighted sum is scaled to a 0..100
score. The factors dict is returned alongside so the verdict is auditable.

Honest caveat: these are investigative heuristics, not proof of wrongdoing.
They flag *patterns worth investigating*. A sanction hit overrides everything
(maximum score).
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass

# Factor weights (sum = 1.0). Tunable; documented in the report.
WEIGHTS = {
    "fragmentation": 0.30,   # many outputs / peeling pattern
    "round_amounts": 0.25,   # classic structuring marker
    "churn": 0.20,           # volume moved >> balance
    "dust": 0.15,            # many tiny outputs (sweeping)
    "velocity": 0.10,        # transactions per day
}


@dataclass
class RiskResult:
    score: float          # 0..100
    band: str             # LOW | ELEVATED | HIGH | CRITICAL
    factors: dict         # explainable breakdown


def _band(score: float) -> str:
    if score >= 80:
        return "CRITICAL"
    if score >= 60:
        return "HIGH"
    if score >= 35:
        return "ELEVATED"
    return "LOW"


def _clamp(x: float) -> float:
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def score_wallet(balance: float, txs: list[dict], sanctioned: bool = False) -> RiskResult:
    """
    Compute a risk score from on-chain transactions.

    Args:
        balance: native balance of the wallet (e.g. BTC).
        txs: list of transaction dicts (BTC-style: each may have 'out' list).
        sanctioned: if True, score is forced to 100 (CRITICAL).
    """
    if sanctioned:
        return RiskResult(score=100.0, band="CRITICAL",
                          factors={"sanction_hit": True})

    if not txs:
        return RiskResult(score=0.0, band="LOW", factors={"no_data": True})

    outputs: list[float] = []
    timestamps: list[int] = []
    for tx in txs:
        ts = tx.get("time") or tx.get("block_timestamp")
        if ts:
            timestamps.append(int(ts))
        for o in tx.get("out", []) or []:
            v = o.get("value")
            if v is not None:
                outputs.append(float(v))

    if not outputs:
        return RiskResult(score=0.0, band="LOW", factors={"no_outputs": True})

    arr = __import__("numpy").array(outputs, dtype=float)

    # --- factors ---
    fragmentation = _clamp(arr.size / 12.0)

    # Round amounts: divisible by 10000 satoshis (clean numbers).
    round_ratio = float((arr % 10000 == 0).mean())

    # Churn: total volume vs balance.
    total_out = arr.sum() / 1e8  # BTC
    churn = _clamp((total_out / balance) if balance > 0 else 0.5)

    # Dust: outputs < 0.0005 BTC.
    dust_ratio = float((arr / 1e8 < 0.0005).mean())

    # Velocity: transactions per day over the observed window.
    if len(timestamps) >= 2:
        span_days = max((max(timestamps) - min(timestamps)) / 86400.0, 1.0)
        velocity = _clamp(len(txs) / (span_days * 10.0))
    else:
        velocity = _clamp(len(txs) / 10.0)

    factors_raw = {
        "fragmentation": fragmentation,
        "round_amounts": round_ratio,
        "churn": churn,
        "dust": dust_ratio,
        "velocity": velocity,
    }

    raw = sum(WEIGHTS[k] * v for k, v in factors_raw.items())
    # Logistic calibration so mid-range signals don't dominate.
    score = 100.0 / (1.0 + math.exp(-8.0 * (raw - 0.5)))
    score = round(score, 1)

    return RiskResult(score=score, band=_band(score),
                      factors={k: round(v, 3) for k, v in factors_raw.items()})


def score_fiat_row(risk_0_1: float) -> RiskResult:
    """Map a normalized anomaly score (0..1) to the 0..100 scale."""
    risk_0_1 = _clamp(risk_0_1)
    score = round(risk_0_1 * 100.0, 1)
    return RiskResult(score=score, band=_band(score),
                      factors={"anomaly_score": round(risk_0_1, 3)})
