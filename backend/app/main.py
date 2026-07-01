"""G-FILID Pro — FastAPI application entrypoint.

Run:  uvicorn app.main:app --reload
Docs: http://localhost:8000/docs
"""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.core.sanctions import sanctions
from app.database import init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
log = logging.getLogger("g-filid")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- startup ---
    log.info("Starting %s (%s)", settings.app_name, settings.environment)
    init_db()
    log.info("Database initialized.")
    # Load the OFAC sanctions list (uses disk cache; downloads only if stale).
    loaded = sanctions.refresh()
    log.info("Sanctions index loaded: %d addresses.", loaded)
    yield
    # --- shutdown ---
    log.info("Shutting down.")


app = FastAPI(
    title="G-FILID Pro API",
    description=(
        "Forensic financial intelligence engine. "
        "Wallet scanning with calibrated risk scoring + real OFAC sanctions screening. "
        "Honest scope: outputs are investigative leads, not judicial determinations."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow a separate frontend (Vite dev server, etc.).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # tighten to your frontend URL in production
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers.
from app.api import sanctions as sanctions_api  # noqa: E402
from app.api import wallets as wallets_api      # noqa: E402
from app.api import fiat as fiat_api            # noqa: E402
from app.api import reports as reports_api      # noqa: E402

app.include_router(wallets_api.router)
app.include_router(sanctions_api.router)
app.include_router(fiat_api.router)
app.include_router(reports_api.router)


@app.get("/", tags=["health"])
def root():
    return {"app": settings.app_name, "status": "ok"}


@app.get("/health", tags=["health"])
def health():
    s = sanctions.stats()
    return {
        "status": "ok",
        "sanctions_loaded": s["addresses_loaded"],
        "sanctions_updated": s["list_updated"],
    }
