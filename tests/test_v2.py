from fastapi.testclient import TestClient
from main import app
from src import storage
import pytest

client = TestClient(app)
base = dict(
    city="Pune",
    actual_monthly_income=50000,
    monthly_expenses=40000,
    monthly_emi=4000,
    home_years=1,
    preset_costs={"New Home": 132000},
    preset_savings={"New Home": 12000},
    expected_investment_return=0,
    annual_inflation=0,
)


def test_home():
    p = client.post("/plan", json=base).json()
    assert p["predicted_monthly_salary"] is None
    assert p["total_required_monthly_sip"] == 10000
    assert p["projection"][-1]["balance"] == 84000
    assert p["overall_shortfall_or_surplus"] == 4000


def test_custom():
    payload = dict(base, custom_goals=[dict(name="Trip", years=2, cost_today=120000)])
    p = client.post("/plan", json=payload).json()
    assert [g["allocated_monthly_sip"] for g in p["goals"]] == [4000, 2000]
    assert p["projection"][-1]["balance"] == 108000
    assert client.post("/plan", json=dict(base, custom_goals=[{}])).status_code == 422
    assert (
        client.post("/plan", json=dict(base, monthly_emi=20000)).json()[
            "available_monthly_capacity"
        ]
        == 0
    )


def test_tools():
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/options").json()["roles"]
    assert client.get("/model/performance").json()["test_metrics"]["MAE"] == 43408.86
    r = client.post(
        "/scenario",
        json=dict(baseline=base, proposed=dict(base, home_years=2, savings_percent=10)),
    ).json()
    assert r["delta"]["overall_shortfall_or_surplus"] == -4000
    assert (
        client.post(
            "/emi", json=dict(principal=12000, annual_rate=0, months=12)
        ).json()["emi"]
        == 1000
    )
    pdf = client.post("/report", json=base)
    assert pdf.content.startswith(b"%PDF") and pdf.content.rstrip().endswith(b"%%EOF")


def test_private(tmp_path, monkeypatch):
    monkeypatch.setenv("DREAM_DB", str(tmp_path / "test.db"))

    def account(name):
        body = dict(username=name, password="example-test-only")
        assert client.post("/auth/register", json=body).status_code == 201
        assert (
            client.post(
                "/auth/login", json=dict(body, password="invalid-test-only")
            ).status_code
            == 401
        )
        return dict(
            Authorization="Bearer "
            + client.post("/auth/login", json=body).json()["token"]
        )

    a, b = account("first"), account("second")
    i = client.post("/plans", headers=a, json=base).json()["id"]
    path = f"/plans/{i}"
    assert client.get(path, headers=a).json()["plan"]["city"] == "Pune"
    assert client.get("/plans", headers=b).json() == []
    assert (
        client.get(path, headers=b).status_code
        == client.delete(path, headers=b).status_code
        == 404
    )
    assert client.delete(path, headers=a).is_success
    client.post("/plans", headers=a, json=base)
    assert client.delete("/account", headers=a).is_success
    assert client.get("/plans", headers=a).status_code == 401
    with storage.database() as db:
        assert not db.execute("SELECT * FROM plans").fetchall()
        db.execute("UPDATE sessions SET expires=0")
    assert client.get("/plans", headers=b).status_code == 401


def test_local(monkeypatch):
    monkeypatch.setattr(
        "main.get_advisor_note", lambda _: pytest.fail("unexpected external call")
    )
    assert (
        "4,000" in client.post("/plan/advice", json=base).json()["ai_advisor_feedback"]
    )


def test_opt_in(monkeypatch):
    import src.advisor as advisor
    from unittest.mock import Mock

    mock = Mock()
    mock.return_value.status_code = 503
    monkeypatch.setattr(advisor, "API_KEY", "test-placeholder")
    monkeypatch.setattr(advisor.requests, "post", mock)
    resp = client.post(
        "/plan/advice?allow_groq=true", json=dict(base, name="PrivateName")
    )
    assert "Groq API unavailable" in resp.json()["ai_advisor_feedback"]
    assert "PrivateName" not in str(mock.call_args.kwargs["json"])
    assert "Pune" not in str(mock.call_args.kwargs["json"])


def test_funded_and_inflation():
    p = client.post(
        "/plan",
        json=dict(base, annual_inflation=0.10, preset_savings={"New Home": 150000}),
    ).json()
    assert p["goals"][0]["future_cost"] == 145200
    assert p["total_required_monthly_sip"] == 0
    assert p["overall_shortfall_or_surplus"] == -6000


@pytest.mark.parametrize("query", ["What is a SIP?", "What is an EMI?", "What is RAG?"])
def test_terms(query):
    r = client.post("/rag/query", json={"query": query}).json()
    assert r["grounded"]
    assert r["sources"][0]["source"] in r["answer"]


def test_bad_password_is_redacted():
    response = client.post(
        "/auth/register", json={"username": "test", "password": "too-short"}
    )
    assert response.status_code == 422
    assert "too-short" not in response.text


def test_api_docs():
    assert "/plan" in client.get("/openapi.json").json()["paths"]


def test_fractional_paisa_shortfall():
    payload = dict(base, preset_costs={"New Home": 84000.01})
    response = client.post("/plan", json=payload)
    assert response.headers["cache-control"] == "no-store"
    result = response.json()
    assert result["total_required_monthly_sip"] == 6000.01
    assert result["overall_shortfall_or_surplus"] == 0.01
    assert result["overall_status"] != "Achievable"


def test_long_horizon_does_not_round_sip_to_zero():
    payload = dict(
        base,
        home_years=50,
        expected_investment_return=0.30,
        preset_savings={},
        preset_costs={"New Home": 1000},
    )
    goal = client.post("/plan", json=payload).json()["goals"][0]
    assert goal["required_monthly_sip"] == 0.01
    assert goal["projected_balance"] >= goal["future_cost"]
