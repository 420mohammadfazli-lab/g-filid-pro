"""Solana client (public mainnet RPC)."""
from __future__ import annotations

from app.blockchain.base import BaseClient, cached_ttl, validate


class SolanaClient(BaseClient):
    @cached_ttl()
    def fetch(self, address: str) -> dict:
        if not validate("sol", address):
            raise ValueError("Invalid Solana address")
        payload = {"jsonrpc": "2.0", "id": 1, "method": "getBalance", "params": [address]}
        data = self._post("https://api.mainnet-beta.solana.com", json=payload)
        return {
            "balance": data["result"]["value"] / 1e9,
            "symbol": "SOL",
            "tx_count": 0,
            "txs": [],
            "raw": data,
        }


sol_client = SolanaClient()
