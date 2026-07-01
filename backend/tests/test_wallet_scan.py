"""Tests for the wallet-scan orchestrator with mocked RPC clients."""
from unittest.mock import patch

import pytest

from app.services import wallet_scan
from app.services.wallet_scan import scan_wallet, InvalidAddressError


def _fake_btc_data():
    return {
        "balance": 2.5,
        "symbol": "BTC",
        "tx_count": 3,
        "txs": [
            {"time": 1700000000, "out": [{"value": 50000000}, {"value": 30000000}]},
            {"time": 1700001000, "out": [{"value": 10000} for _ in range(40)]},
        ],
    }


def test_scan_invalid_address_raises(db_session):
    with pytest.raises(InvalidAddressError):
        scan_wallet(db_session, "btc", "not-a-valid-address")


def test_scan_persists_record(db_session):
    with patch.object(wallet_scan.btc_client, "fetch", return_value=_fake_btc_data()):
        record = scan_wallet(db_session, "btc", "1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2")

    assert record.chain == "btc"
    assert record.balance == 2.5
    assert record.risk_score > 0
    assert record.risk_band in {"LOW", "ELEVATED", "HIGH", "CRITICAL"}
    assert isinstance(record.risk_factors, dict)


def test_scan_sanction_override(db_session):
    """If OFAC hits, the wallet is flagged CRITICAL regardless of pattern."""
    fake_sanction = {
        "sanctioned": True, "entity": "EVIL FINANCE", "chain": "btc",
        "source": "OFAC SDN", "list_updated": "2026-01-01",
    }
    with patch.object(wallet_scan.btc_client, "fetch", return_value=_fake_btc_data()), \
         patch.object(wallet_scan.sanctions, "check", return_value=fake_sanction):
        record = scan_wallet(db_session, "btc", "1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2")

    assert record.sanctioned is True
    assert record.sanction_entity == "EVIL FINANCE"
    assert record.risk_band == "CRITICAL"
    assert record.risk_score == 100.0
