"""OFAC SDN sanctions feed.

Downloads the official SDN CSV from the U.S. Treasury, parses real digital
currency addresses (format: "Digital Currency Address - XBT, <addr>"), and
indexes them for O(1) lookup.

This is REAL data, not a mock list.
"""
from __future__ import annotations

import csv
import logging
import re
import threading
from datetime import datetime, timezone
from pathlib import Path

import requests

from app.config import settings

log = logging.getLogger("g-filid.sanctions")

# OFAC currency codes -> our canonical chain names.
CURRENCY_CODE_MAP = {
    "XBT": "btc",
    "BTC": "btc",
    "ETH": "eth",
    "XMR": "xmr",
    "LTC": "ltc",
    "ZEC": "zec",
    "DASH": "dash",
    "XRP": "xrp",
    "SOL": "sol",
    "TRX": "tron",
    "USDT": "tron",  # most sanctioned USDT addresses are TRC-20
}

# Matches: "Digital Currency Address - XBT 389Sft4nJFkPGhbagk9FN4jXncA9piYTuU"
# OFAC sometimes uses ", " and sometimes a space; we tolerate both.
ADDRESS_RE = re.compile(
    r"Digital Currency Address\s*-\s*([A-Za-z0-9]+)\s*[;,]?\s*([A-Za-z0-9]{20,})",
    re.IGNORECASE,
)


class SanctionsService:
    """Thread-safe in-memory index of sanctioned digital-currency addresses."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._addresses: dict[str, dict] = {}   # address(lower) -> {entity, chain}
        self._last_updated: str | None = None
        self._loaded = False

    # ---------- loading ----------
    def load_from_file(self, path: str | Path) -> int:
        """Parse a local SDN CSV file. Returns the number of addresses indexed."""
        path = Path(path)
        if not path.exists():
            log.warning("SDN file not found: %s", path)
            return 0

        count = 0
        addr_index: dict[str, dict] = {}
        with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as fh:
            reader = csv.reader(fh)
            for row in reader:
                if len(row) < 6:
                    continue
                name = row[1].strip()
                remarks = row[5].strip() if len(row) > 5 else ""
                # SDN remarks also hold the digital-currency addresses.
                for code, raw_addr in ADDRESS_RE.findall(remarks):
                    chain = CURRENCY_CODE_MAP.get(code.upper(), code.lower())
                    addr_index[raw_addr.lower()] = {
                        "entity": name or "OFAC SDN entity",
                        "chain": chain,
                        "address": raw_addr,
                    }
                    count += 1

        with self._lock:
            self._addresses = addr_index
            self._loaded = True
            self._last_updated = datetime.now(timezone.utc).isoformat()
        log.info("Loaded %d sanctioned addresses from %s", count, path.name)
        return count

    def refresh(self, force: bool = False) -> int:
        """Download the SDN CSV (cached on disk for ofac_refresh_hours) and reload."""
        cache_path = Path(settings.ofac_cache_path)

        # Use cached file if it is fresh enough.
        cache_fresh = (
            cache_path.exists()
            and not force
            and (datetime.now(timezone.utc).timestamp() - cache_path.stat().st_mtime)
            < settings.ofac_refresh_hours * 3600
        )

        if not cache_fresh:
            log.info("Downloading OFAC SDN list from %s", settings.ofac_sdn_url)
            try:
                r = requests.get(
                    settings.ofac_sdn_url,
                    timeout=settings.http_timeout * 3,
                    stream=True,
                )
                r.raise_for_status()
                with cache_path.open("wb") as fh:
                    for chunk in r.iter_content(chunk_size=65536):
                        if chunk:
                            fh.write(chunk)
                log.info("Saved SDN list to %s", cache_path)
            except requests.RequestException as e:
                log.error("Failed to download SDN list: %s", e)
                if not cache_path.exists():
                    return 0  # nothing to load

        return self.load_from_file(cache_path)

    # ---------- query ----------
    def check(self, address: str) -> dict:
        """O(1) lookup. Returns {sanctioned, entity, chain, source, list_updated}."""
        addr = (address or "").strip().lower()
        with self._lock:
            hit = self._addresses.get(addr)
        if hit:
            return {
                "sanctioned": True,
                "entity": hit["entity"],
                "chain": hit["chain"],
                "source": "OFAC SDN",
                "list_updated": self._last_updated,
            }
        return {
            "sanctioned": False,
            "entity": None,
            "chain": None,
            "source": "OFAC SDN",
            "list_updated": self._last_updated,
        }

    def stats(self) -> dict:
        with self._lock:
            return {
                "addresses_loaded": len(self._addresses),
                "list_updated": self._last_updated,
                "loaded": self._loaded,
            }


# Module-level singleton used across the app.
sanctions = SanctionsService()
