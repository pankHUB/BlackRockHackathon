from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
BASE = "/blackrock/challenge/v1"


def test_parse():
    r = client.post(f"{BASE}/transactions:parse", json=[
        {"date": "2023-10-12 20:15:30", "amount": 250},
        {"date": "2023-01-01 00:00:00", "amount": 500},  # exact multiple
    ])
    assert r.status_code == 200
    data = r.json()
    assert data[0]["ceiling"] == 300 and data[0]["remanent"] == 50
    assert data[1]["ceiling"] == 600 and data[1]["remanent"] == 100


def test_validator():
    r = client.post(f"{BASE}/transactions:validator", json={
        "wage": 50000,
        "transactions": [
            {"date": "2023-01-15 10:30:00", "amount": 2000, "ceiling": 2100, "remanent": 100},
            {"date": "2023-07-10 09:15:00", "amount": -250, "ceiling": 200, "remanent": 30},
            {"date": "2023-01-15 10:30:00", "amount": 2000, "ceiling": 2100, "remanent": 100},  # dup
        ],
    })
    assert r.status_code == 200
    data = r.json()
    assert len(data["valid"]) == 1
    msgs = [i["message"] for i in data["invalid"]]
    assert any("Negative" in m for m in msgs)
    assert any("Duplicate" in m for m in msgs)


def test_filter():
    r = client.post(f"{BASE}/transactions:filter", json={
        "q": [{"fixed": 0, "start": "2023-07-01 00:00:00", "end": "2023-07-31 23:59:59"}],
        "p": [{"extra": 25, "start": "2023-10-01 08:00:00", "end": "2023-12-31 19:59:59"}],
        "k": [{"start": "2023-01-01 00:00:00", "end": "2023-12-31 23:59:59"}],
        "wage": 50000,
        "transactions": [
            {"date": "2023-02-28 15:49:20", "amount": 375},
            {"date": "2023-07-01 21:59:00", "amount": 620},
            {"date": "2023-10-12 20:15:30", "amount": 250},
        ],
    })
    assert r.status_code == 200
    valid = {t["date"][:10]: t for t in r.json()["valid"]}
    assert valid["2023-02-28"]["remanent"] == 25   # no rules
    assert valid["2023-07-01"]["remanent"] == 0    # q sets fixed=0
    assert valid["2023-10-12"]["remanent"] == 75   # 50 + 25 from p


def test_returns_nps():
    r = client.post(f"{BASE}/returns:nps", json={
        "age": 29, "wage": 50000, "inflation": 5.5,
        "q": [{"fixed": 0, "start": "2023-07-01 00:00:00", "end": "2023-07-31 23:59:59"}],
        "p": [{"extra": 25, "start": "2023-10-01 08:00:00", "end": "2023-12-31 19:59:59"}],
        "k": [{"start": "2023-01-01 00:00:00", "end": "2023-12-31 23:59:59"}],
        "transactions": [
            {"date": "2023-02-28 15:49:20", "amount": 375},
            {"date": "2023-07-01 21:59:00", "amount": 620},
            {"date": "2023-10-12 20:15:30", "amount": 250},
            {"date": "2023-12-17 08:09:45", "amount": 480},
        ],
    })
    assert r.status_code == 200
    data = r.json()
    assert data["totalTransactionAmount"] == 1725.0
    assert data["savingsByDates"][0]["amount"] == 145.0
    assert data["savingsByDates"][0]["taxBenefit"] == 0.0  # income below 7L


def test_returns_index():
    r = client.post(f"{BASE}/returns:index", json={
        "age": 29, "wage": 50000, "inflation": 5.5,
        "q": [], "p": [],
        "k": [{"start": "2023-01-01 00:00:00", "end": "2023-12-31 23:59:59"}],
        "transactions": [{"date": "2023-02-28 15:49:20", "amount": 375}],
    })
    assert r.status_code == 200
    s = r.json()["savingsByDates"][0]
    assert s["taxBenefit"] == 0.0
    assert s["profit"] >= 0


def test_performance():
    r = client.get(f"{BASE}/performance")
    assert r.status_code == 200
    data = r.json()
    assert "time" in data and "memory" in data and "threads" in data
    assert data["threads"] > 0
    assert "MB" in data["memory"]


def test_health():
    r = client.get("/health")
    assert r.status_code == 200


def test_tax_logic():
    from app.core.finance import compute_tax
    assert compute_tax(600_000) == 0.0        # below 7L, no tax
    assert compute_tax(800_000) == 10_000.0   # 10% on 1L above 7L
    assert compute_tax(1_600_000) == 150_000.0
