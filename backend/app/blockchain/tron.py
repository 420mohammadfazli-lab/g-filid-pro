"""TRON client (TronGrid public API)."""
from __future__ import annotations

from app.blockchain.base import BaseClient, cached_ttl, validate


class TronClient(BaseClient):
    @cached_ttl()
    def fetch(self, address: str) -> dict:
        if not validate("tron", address):
            raise ValueError("Invalid TRON address")
        data = self._get(f"https://api.trongrid.io/v1/accounts/{address}")
        if not data.get("success") or not data.get("data"):
            raise RuntimeError("TRON account not found or inactive")
        return {
            "balance": data["data"][0]["balance"] / 1e6,
            "symbol": "TRX",
            "tx_count": 0,
            "txs": [],
            "raw": data,
        }


tron_client = TronClient()
