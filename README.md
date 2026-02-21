# BlackRock Self-Saving Retirement API

Automated micro-savings retirement system built with Python + FastAPI.

## Project Structure

```
blk-hacking/
├── app/
│   ├── main.py                  # FastAPI app + router registration
│   ├── models/schemas.py        # All Pydantic request/response models
│   ├── core/finance.py          # Pure financial calculation logic
│   ├── services/
│   │   ├── transaction_service.py   # Parse / validate / filter pipeline
│   │   └── returns_service.py       # Investment return calculations
│   └── routers/
│       ├── transactions.py      # Endpoints 1–3
│       └── returns.py           # Endpoints 4–5
├── tests/
│   └── test_api.py              # Full test suite (integration + unit)
├── Dockerfile
├── compose.yaml
└── requirements.txt
```

## Running Locally

**Prerequisites:** Python 3.12+

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --host 0.0.0.0 --port 5477 --reload
```

API is available at: `http://localhost:5477`  
Interactive docs: `http://localhost:5477/docs`

---

## Running with Docker

```bash
# Build
docker build -t blk-hacking-ind-{name-lastname} .

# Run
docker run -d -p 5477:5477 blk-hacking-ind-{name-lastname}
```

Or with Docker Compose:

```bash
docker compose up -d
```

## Using the Pre-built Image

If you have the exported image file (`blk-hacking-api.tar.gz`):

```bash
# Load the image
docker load < blk-hacking-api.tar.gz

# Run it
docker run -d -p 5477:5477 blk-hacking-api
```

---

## Running Tests

```bash
# From the project root
pytest tests/ -v
```

---

## API Endpoints

All endpoints are prefixed with `/blackrock/challenge/v1`.

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/transactions:parse` | Calculate ceiling + remanent per expense |
| `POST` | `/transactions:validator` | Flag invalid/duplicate transactions |
| `POST` | `/transactions:filter` | Apply q/p/k temporal rules |
| `POST` | `/returns:nps` | NPS investment returns (7.11%, tax benefit) |
| `POST` | `/returns:index` | Index fund returns (14.49%, no tax) |
| `GET`  | `/performance` | Uptime, memory, thread count |
| `GET`  | `/health` | Health check |

---

## Business Rules Summary

### Remanent Calculation
- `ceiling = next multiple of 100 above amount` (e.g. 250 → 300, 500 → 600)
- `remanent = ceiling - amount`

### Period Processing Order
1. Compute ceiling + remanent
2. Apply **q rules** — replace remanent with `fixed` (latest start date wins on conflict)
3. Apply **p rules** — add `extra` to remanent (all matching periods stack)
4. Group by **k periods** — sum remanents independently per range

### Investment Returns
- `A = P × (1 + r)^t` where `t = max(60 - age, 5)`
- Inflation adjustment: `A_real = A / (1 + inflation%)^t`
- NPS: 7.11% rate, tax benefit via `min(invested, 10% of annual_income, ₹2,00,000)`
- Index: 14.49% rate, no tax benefit

### Tax Slabs
| Income | Rate |
|--------|------|
| 0 – ₹7L | 0% |
| ₹7L – ₹10L | 10% on excess |
| ₹10L – ₹12L | 15% on excess |
| ₹12L – ₹15L | 20% on excess |
| > ₹15L | 30% on excess |
