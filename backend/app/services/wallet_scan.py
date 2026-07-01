"""Wallet scan orchestrator: fetch -> score -> sanction check -> persist."""
from __future__ import annotations

import logging

from sqlalchemy.orm import Session

from app.blockchain import evm as evm_mod
from app.blockchain.btc import btc_client
from app.blockchain.sol import sol_client
from app.blockchain.tron import tron_client
from app.blockchain.base import validate
from app.core.risk_scoring import score_wallet
from app.core.sanctions import sanctions
from app.models import WalletScan

log = logging.getLogger("g-filid.scan")

EVM_CHAINS = {"eth", "polygon", "arbitrum", "base"}
CHAIN_SYMBOLS = {"btc": "BTC", "sol": "SOL", "tron": "TRX"}


class InvalidAddressError(ValueError):
    pass


class ChainUnavailableError(RuntimeError):
    pass


def scan_wallet(db: Session, chain: str, address: str) -> WalletScan:
    chain = chain.lower()
    address = address.strip()

    if not validate(chain, address):
        raise InvalidAddressError(f"Invalid {chain} address: {address}")

    # 1. Fetch on-chain data.
    try:
        if chain == "btc":
            data = btc_client.fetch(address)
        elif chain in EVM_CHAINS:
            data = evm_mod.get_evm_client(chain).fetch(address)
        elif chain == "sol":
            data = sol_client.fetch(address)
        elif chain == "tron":
            data = tron_client.fetch(address)
        else:
            raise ChainUnavailableError(f"Unsupported chain: {chain}")
    except (ValueError, RuntimeError) as e:
        raise ChainUnavailableError(str(e))

    # 2. Sanction check against the live OFAC index.
    sanction = sanctions.check(address)

    # 3. Risk score (BTC has rich tx data; others fall back gracefully).
    risk = score_wallet(
        balance=data["balance"],
        txs=data.get("txs", []),
        sanctioned=sanction["sanctioned"],
    )

    # 4. Persist.
    record = WalletScan(
        chain=chain,
        address=address,
        balance=float(data["balance"]),
        tx_count=int(data.get("tx_count", 0)),
        risk_score=float(risk.score),
        risk_band=risk.band,
        risk_factors=risk.factors,
        sanctioned=bool(sanction["sanctioned"]),
        sanction_entity=sanction.get("entity"),
        raw={"symbol": data.get("symbol", CHAIN_SYMBOLS.get(chain, ""))},
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    log.info("scan %s:%s -> score=%.1f sanctioned=%s",
             chain, address[:12], risk.score, sanction["sanctioned"])
    return record
