# 🏛️ G-FILID Pro

**Forensic financial intelligence engine** — wallet scanning with calibrated
risk scoring and **real OFAC sanctions screening**.

> ⚠️ **Honest scope.** Outputs are **investigative leads**, not judicial
> determinations and not proof of wrongdoing. Every verdict must be
> corroborated by a qualified human analyst before any legal action.

---

## ✅ Phase 1 — Backend (done)

A modular FastAPI backend with:

| Module | What it does |
|--------|--------------|
| `core/sanctions.py` | Downloads the **real OFAC SDN list** from the U.S. Treasury, parses sanctioned digital-currency addresses, and indexes them for O(1) lookup. |
| `core/risk_scoring.py` | Calibrated 0–100 risk score from on-chain patterns (fragmentation, round amounts, churn, dust, velocity). A sanction hit forces CRITICAL. |
| `core/anomaly.py` | IsolationForest anomaly detection on uploaded financial datasets. |
| `blockchain/*` | BTC / EVM (ETH, Polygon, Arbitrum, Base) / SOL / TRON clients with timeout, retry, and TTL caching. |
| `services/wallet_scan.py` | Orchestrates: fetch → score → sanction check → persist. |
| `reports/pdf.py` | PDF report with a **reproducible SHA-256 integrity hash**. |
| `api/*` | REST endpoints under `/scan`, `/sanctions`, `/reports`, plus `/health`. |

### API endpoints
```
GET  /                                   health
GET  /health                             status + sanctions count
POST /scan/wallet                        scan BTC/EVM/SOL/TRON wallet
POST /scan/fiat                          upload CSV/XLSX -> anomaly detection
GET  /sanctions/refresh                  reload OFAC list
GET  /sanctions/check/{address}          screen an address
GET  /sanctions/stats                    index size + last update
POST /reports/wallet/{scan_id}           build a report
GET  /reports/{id}                       report metadata
GET  /reports/{id}/pdf                   download PDF
GET  /reports/verify/{hash_or_id}        verify integrity
```

Interactive docs at `http://localhost:8000/docs` once running.

---

## 🔧 Setup

```bash
cd backend

# 1. Install deps
pip install -r requirements.txt

# 2. Configure secrets (never commit real keys)
copy .env.example .env       # Windows
# then edit .env and set ALCHEMY_KEY

# 3. Run tests
pytest

# 4. Start the server
uvicorn app.main:app --reload
```

On first startup the app downloads the OFAC SDN list (~5 MB) and caches it
in `data/sdn.csv`; it refreshes every 24 hours.

---

## 🔒 Security & integrity notes

- **No hardcoded keys.** `ALCHEMY_KEY` comes from the environment.
- **The OFAC feed is real** — sourced from `sanctionslist.ofac.treas.gov`.
  The list's last update timestamp is shown in every screening result.
- **The integrity hash is reproducible.** It is a SHA-256 over a stable JSON
  serialization of the report payload, so any tampering is detectable.
- **Risk scores are heuristics.** They flag patterns worth investigating;
  false positives are expected, especially with thin data.

## 🧪 Tests

```bash
pytest
```
Covers: OFAC parsing, risk-score calibration & bands, wallet-scan
orchestration (mocked RPC), and app boot.

---

## 🚧 Roadmap

- **Phase 2** — Fiat dataset enrichment + report history dashboard
- **Phase 3** — React/TypeScript frontend
- **Phase 4** — Docker Compose + CI

---

© 2026 G-FILID Pro — FOR INVESTIGATIVE USE
