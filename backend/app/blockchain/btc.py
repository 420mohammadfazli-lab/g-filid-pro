"""Bitcoin client (blockchain.info public API)."""
from __future__ import annotations

from app.blockchain.base import BaseClient, cached_ttl, validate


class BitcoinClient(BaseClient):
    @cached_ttl()
    def fetch(self, address: str) -> dict:
        if not validate("btc", address):
            raise ValueError("Invalid BTC address")
        data = self._get(f"https://blockchain.info/rawaddr/{address}")
        return {
            "balance": data.get("final_balance", 0) / 1e8,
            "tx_count": data.get("n_tx", 0),
            "txs": (data.get("txs") or [])[:100],
            "raw": data,
        }


btc_client = BitcoinClient()
