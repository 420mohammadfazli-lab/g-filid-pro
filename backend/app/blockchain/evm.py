"""EVM-chain clients (Ethereum, Polygon, Arbitrum, Base) via Alchemy JSON-RPC."""
from __future__ import annotations

from app.blockchain.base import BaseClient, cached_ttl, validate
from app.config import settings

# Alchemy RPC URLs per chain (key uses Alchemy key from env).
ALCHEMY_RPC = {
    "eth": f"https://eth-mainnet.g.alchemy.com/v2/{settings.alchemy_key}",
    "polygon": f"https://polygon-mainnet.g.alchemy.com/v2/{settings.alchemy_key}",
    "arbitrum": f"https://arb-mainnet.g.alchemy.com/v2/{settings.alchemy_key}",
    "base": f"https://base-mainnet.g.alchemy.com/v2/{settings.alchemy_key}",
}

# Decimals per native token.
DECIMALS = {"eth": 18, "polygon": 18, "arbitrum": 18, "base": 18}
SYMBOLS = {"eth": "ETH", "polygon": "MATIC", "arbitrum": "ARB", "base": "BASE"}


class EvmClient(BaseClient):
    def __init__(self, chain: str) -> None:
        if chain not in ALCHEMY_RPC:
            raise ValueError(f"Unsupported EVM chain: {chain}")
        if not settings.alchemy_key:
            raise RuntimeError("ALCHEMY_KEY not set (required for EVM chains)")
        self.chain = chain
        self.rpc_url = ALCHEMY_RPC[chain]

    @cached_ttl()
    def fetch(self, address: str) -> dict:
        if not validate(self.chain, address):
            raise ValueError(f"Invalid {self.chain} address")
        payload = {
            "jsonrpc": "2.0", "id": 1,
            "method": "eth_getBalance", "params": [address, "latest"],
        }
        data = self._post(self.rpc_url, json=payload)
        if "result" not in data:
            err = data.get("error", {}).get("message", "unknown error")
            raise RuntimeError(f"RPC error: {err}")
        balance_wei = int(data["result"], 16)
        return {
            "balance": balance_wei / 10 ** DECIMALS[self.chain],
            "symbol": SYMBOLS[self.chain],
            "tx_count": 0,   # eth_getBalance doesn't return tx history
            "txs": [],
            "raw": data,
        }


def get_evm_client(chain: str) -> EvmClient:
    return EvmClient(chain)
