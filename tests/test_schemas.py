"""
Unit tests for src/schemas.py.
Covers Pydantic models, input validation boundaries, custom validators, and serialization.
"""

import pytest
from pydantic import ValidationError

from src.schemas import GoalResult, PlanRequest, PlanResponse


def test_plan_request_valid():
    req = PlanRequest(
        name="Anjali",
        age=24,
        city="Bangalore",
        education="B.Tech",
        job_role="Software Engineer",
        savings_percent=25.0,
        expected_investment_return=0.10,
        marriage_years=5,
        car_years=3,
        home_years=10,
    )
    assert req.name == "Anjali"
    assert req.age == 24
    assert req.savings_percent == 25.0


def test_plan_request_invalid_age():
    with pytest.raises(ValidationError):
        PlanRequest(
            age=16,  # ge=18
            city="Delhi",
            education="BCA",
            job_role="QA Engineer",
            savings_percent=20.0,
        )


def test_plan_request_invalid_savings_percent():
    with pytest.raises(ValidationError):
        PlanRequest(
            age=25,
            city="Pune",
            education="MBA",
            job_role="Business Analyst",
            savings_percent=0.0,  # <= 0 rejected
        )

    with pytest.raises(ValidationError):
        PlanRequest(
            age=25,
            city="Pune",
            education="MBA",
            job_role="Business Analyst",
            savings_percent=120.0,  # > 100 rejected
        )


def test_plan_request_invalid_expected_return():
    with pytest.raises(ValidationError):
        PlanRequest(
            age=25,
            city="Pune",
            education="MBA",
            job_role="Business Analyst",
            savings_percent=20.0,
            expected_investment_return=-0.05,
        )

    with pytest.raises(ValidationError):
        PlanRequest(
            age=25,
            city="Pune",
            education="MBA",
            job_role="Business Analyst",
            savings_percent=20.0,
            expected_investment_return=0.80,  # > 0.5 rejected
        )


def test_goal_result_and_plan_response_serialization():
    goal = GoalResult(
        goal_type="Marriage",
        current_savings=0,
        allocated_monthly_sip=10000,
        projected_balance=750000,
        progress_percent=70,
        cost_source="Override",
        years=5,
        base_cost_today=800000.0,
        future_cost=1070000.0,
        required_monthly_sip=14000.0,
        recommended_category="Medium-Term",
        status="Achievable",
    )
    res = PlanResponse(
        name="Test",
        actual_monthly_income=None,
        budget_monthly_income=40000,
        salary_estimate=None,
        monthly_expenses=0,
        monthly_emi=0,
        projection=[],
        predicted_monthly_salary=50000.0,
        available_monthly_capacity=10000.0,
        goals=[goal],
        total_required_monthly_sip=14000.0,
        overall_shortfall_or_surplus=4000.0,
        overall_status="Challenging",
        assumptions={"annual_inflation": 0.06},
    )
    data = res.model_dump()
    assert data["predicted_monthly_salary"] == 50000.0
    assert len(data["goals"]) == 1
    assert data["goals"][0]["goal_type"] == "Marriage"
