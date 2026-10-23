"""
Integration and API tests for FastAPI endpoints in main.py using TestClient.
Covers GET /, GET /cities, POST /plan, POST /plan/advice, POST /rag/query, and error handling.
"""

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_api_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "AI Financial Dream Planner API Active"}


def test_api_get_cities():
    response = client.get("/cities")
    assert response.status_code == 200
    data = response.json()
    assert "cities" in data
    assert isinstance(data["cities"], list)
    assert "Bangalore" in data["cities"]
    assert "Mumbai" in data["cities"]


def test_api_create_plan_valid_three_goals():
    payload = {
        "name": "Pooja",
        "age": 23,
        "city": "Bangalore",
        "education": "B.Tech",
        "job_role": "Software Engineer",
        "savings_percent": 25.0,
        "expected_investment_return": 0.09,
        "marriage_years": 5,
        "car_years": 4,
        "home_years": 10,
    }
    response = client.post("/plan", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Pooja"
    assert data["predicted_monthly_salary"] > 0
    assert len(data["goals"]) == 3
    assert data["total_required_monthly_sip"] > 0
    assert data["overall_status"] in ("Achievable", "Challenging", "Highly Challenging")


def test_api_create_plan_single_goal():
    payload = {
        "age": 26,
        "city": "Pune",
        "education": "MBA",
        "job_role": "Business Analyst",
        "savings_percent": 20.0,
        "expected_investment_return": 0.10,
        "car_years": 3,
    }
    response = client.post("/plan", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert len(data["goals"]) == 1
    assert data["goals"][0]["goal_type"] == "New Car"


def test_api_create_plan_unknown_city_returns_400():
    payload = {
        "age": 24,
        "city": "Atlantis",
        "education": "B.Tech",
        "job_role": "Software Engineer",
        "savings_percent": 20.0,
        "car_years": 4,
    }
    response = client.post("/plan", json=payload)
    assert response.status_code == 400
    assert "Unknown city 'Atlantis'" in response.json()["detail"]


def test_api_create_plan_no_goals_returns_400():
    payload = {
        "age": 24,
        "city": "Bangalore",
        "education": "B.Tech",
        "job_role": "Software Engineer",
        "savings_percent": 20.0,
    }
    response = client.post("/plan", json=payload)
    assert response.status_code == 400
    assert "At least one goal" in response.json()["detail"]


def test_api_create_plan_invalid_savings_percent_returns_422():
    payload = {
        "age": 24,
        "city": "Bangalore",
        "education": "B.Tech",
        "job_role": "Software Engineer",
        "savings_percent": -10.0,
        "car_years": 4,
    }
    response = client.post("/plan", json=payload)
    assert response.status_code == 422


def test_api_plan_with_advice():
    payload = {
        "name": "Karan",
        "age": 24,
        "city": "Delhi",
        "education": "B.E.",
        "job_role": "DevOps Engineer",
        "savings_percent": 20.0,
        "marriage_years": 6,
    }
    response = client.post("/plan/advice", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "ai_advisor_feedback" in data
    assert isinstance(data["ai_advisor_feedback"], str)
    assert len(data["ai_advisor_feedback"]) > 0


def test_api_plan_with_advice_unknown_city_returns_400():
    payload = {
        "age": 24,
        "city": "UnknownCity",
        "education": "B.E.",
        "job_role": "DevOps Engineer",
        "savings_percent": 20.0,
        "marriage_years": 6,
    }
    response = client.post("/plan/advice", json=payload)
    assert response.status_code == 400


def test_api_rag_query_grounded():
    response = client.post("/rag/query", json={"query": "What is an emergency fund and why is it needed?"})
    assert response.status_code == 200
    data = response.json()
    assert data["grounded"] is True
    assert "emergency fund" in data["answer"].lower()
    assert len(data["sources"]) > 0


def test_api_rag_query_refusal():
    response = client.post("/rag/query", json={"query": "Who is the prime minister of Canada?"})
    assert response.status_code == 200
    data = response.json()
    assert data["grounded"] is False
    assert "not available" in data["answer"].lower()
    assert data["sources"] == []


def test_api_rag_query_missing_field_returns_422():
    response = client.post("/rag/query", json={})
    assert response.status_code == 422
