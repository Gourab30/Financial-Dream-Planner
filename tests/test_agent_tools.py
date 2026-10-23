"""
Unit tests for src/agent_tools.py.
Covers deterministic tool interfaces and tool registry execution.
"""

from src.agent_tools import (
    TOOL_REGISTRY,
    feasibility_tool,
    future_cost_tool,
    investment_calculator_tool,
    recommendation_tool,
    salary_prediction_tool,
)


def test_salary_prediction_tool():
    res = salary_prediction_tool(age=23, city="Bangalore", education="B.Tech", job_role="Software Engineer")
    assert res["tool"] == "salary_prediction_tool"
    assert res["predicted_monthly_salary"] > 0


def test_future_cost_tool():
    res = future_cost_tool(city="Mumbai", goal_type="Marriage", years=5)
    assert res["tool"] == "future_cost_tool"
    assert res["base_cost_today"] > 0
    assert res["future_cost"] > res["base_cost_today"]


def test_investment_calculator_tool():
    res = investment_calculator_tool(target_amount=1000000.0, annual_return_rate=0.10, years=5)
    assert res["tool"] == "investment_calculator_tool"
    assert res["required_monthly_sip"] > 0


def test_feasibility_tool():
    res = feasibility_tool(available_monthly_capacity=10000.0, required_monthly_sip=12000.0)
    assert res["tool"] == "feasibility_tool"
    assert res["shortfall_or_surplus"] == 2000.0
    assert res["status"] == "Challenging"


def test_recommendation_tool():
    res = recommendation_tool(years=2)
    assert res["tool"] == "recommendation_tool"
    assert "Short-Term" in res["recommended_category"]


def test_tool_registry():
    assert len(TOOL_REGISTRY) == 5
    assert "salary_prediction_tool" in TOOL_REGISTRY
    assert "future_cost_tool" in TOOL_REGISTRY
    assert "investment_calculator_tool" in TOOL_REGISTRY
    assert "feasibility_tool" in TOOL_REGISTRY
    assert "recommendation_tool" in TOOL_REGISTRY
