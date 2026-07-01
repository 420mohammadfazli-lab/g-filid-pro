"""Tests for the calibrated risk scoring."""
from app.core.risk_scoring import score_wallet, score_fiat_row, _band


def test_sanctioned_wallet_is_critical():
    res = score_wallet(balance=1.0, txs=[{"out": [{"value": 100}]}], sanctioned=True)
    assert res.score == 100.0
    assert res.band == "CRITICAL"
    assert res.factors["sanction_hit"] is True


def test_empty_wallet_is_low():
    res = score_wallet(balance=0.0, txs=[])
    assert res.score == 0.0
    assert res.band == "LOW"


def test_high_fragmentation_raises_score():
    # 50 tiny outputs -> high fragmentation & dust.
    txs = [{"out": [{"value": 5000} for _ in range(50)], "time": 1700000000}]
    res = score_wallet(balance=1.0, txs=txs)
    assert res.factors["fragmentation"] == 1.0
    assert res.factors["dust"] == 1.0
    # With fragmentation + dust both at 1.0 (churn/velocity low), the score
    # sits firmly in ELEVATED+. Logistic calibration keeps it reasonable.
    assert res.score > 35
    assert res.band in {"ELEVATED", "HIGH", "CRITICAL"}
    # And a clean wallet must score lower than a fragmented one.
    clean = score_wallet(balance=10.0, txs=[{"time": 1700000000, "out": [{"value": 5_0000_0000}]}])
    assert res.score > clean.score


def test_score_is_bounded_0_100():
    txs = [{"out": [{"value": v} for v in range(1, 20)]}]
    res = score_wallet(balance=0.001, txs=txs)
    assert 0.0 <= res.score <= 100.0


def test_fiat_row_mapping():
    # 0.9 anomaly -> score 90 -> CRITICAL (>=80), NOT HIGH.
    res = score_fiat_row(0.9)
    assert res.score == 90.0
    assert res.band == "CRITICAL"

    # 0.7 -> 70 -> HIGH.
    mid = score_fiat_row(0.7)
    assert mid.score == 70.0
    assert mid.band == "HIGH"

    # 0.2 -> 20 -> LOW.
    low = score_fiat_row(0.2)
    assert low.score == 20.0
    assert low.band == "LOW"


def test_bands():
    assert _band(95) == "CRITICAL"
    assert _band(70) == "HIGH"
    assert _band(40) == "ELEVATED"
    assert _band(10) == "LOW"
