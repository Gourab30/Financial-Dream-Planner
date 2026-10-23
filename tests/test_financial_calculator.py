"""
Unit tests for src/financial_calculator.py.
Covers FV, SIP, edge cases (0% return, 0 years, negative inputs), feasibility, shortfall, and category rules.
"""

import pytest

from src.financial_calculator import FinancialCalculator

calc = FinancialCalculator()


def test_fv_standard():
    fv = calc.calculate_future_goal_cost(100000.0, 0.06, 5)
    assert round(fv, 2) == 133822.56


def test_fv_zero_years():
    fv = calc.calculate_future_goal_cost(50000.0, 0.06, 0)
    assert fv == 50000.0


def test_fv_negative_base_cost_raises():
    with pytest.raises(ValueError, match="base_cost cannot be negative"):
        calc.calculate_future_goal_cost(-1000.0, 0.06, 3)


def test_fv_negative_years_raises():
    with pytest.raises(ValueError, match="years cannot be negative"):
        calc.calculate_future_goal_cost(1000.0, 0.06, -3)


def test_sip_standard():
    sip = calc.calculate_required_monthly_sip(1000000.0, 0.12, 5)
    assert sip > 0
    assert 11000 < sip < 13000


def test_sip_zero_return_rate():
    # 0% return rate: monthly investment is simply target / (years * 12)
    target = 120000.0
    years = 2
    sip = calc.calculate_required_monthly_sip(target, 0.0, years)
    assert sip == 5000.0


def test_sip_zero_years_raises():
    with pytest.raises(ValueError, match="years must be a positive integer"):
        calc.calculate_required_monthly_sip(500000.0, 0.09, 0)


def test_sip_negative_years_raises():
    with pytest.raises(ValueError, match="years must be a positive integer"):
        calc.calculate_required_monthly_sip(500000.0, 0.09, -2)


def test_sip_negative_target_raises():
    with pytest.raises(ValueError, match="target_amount cannot be negative"):
        calc.calculate_required_monthly_sip(-500000.0, 0.09, 5)


def test_check_feasibility_success():
    feasible, ratio = calc.check_feasibility(projected_monthly_salary=50000.0, required_monthly_sip=15000.0, max_sip_ratio=0.40)
    assert feasible is True
    assert ratio == 30.0


def test_check_feasibility_exceeds():
    feasible, ratio = calc.check_feasibility(projected_monthly_salary=50000.0, required_monthly_sip=25000.0, max_sip_ratio=0.40)
    assert feasible is False
    assert ratio == 50.0


def test_check_feasibility_invalid_salary_raises():
    with pytest.raises(ValueError, match="projected_monthly_salary must be positive"):
        calc.check_feasibility(projected_monthly_salary=0.0, required_monthly_sip=5000.0)


def test_calculate_shortfall_and_surplus():
    # Shortfall (need more money)
    assert calc.calculate_shortfall(available_monthly_capacity=10000.0, required_monthly_sip=15000.0) == 5000.0
    # Surplus (have extra money)
    assert calc.calculate_shortfall(available_monthly_capacity=20000.0, required_monthly_sip=15000.0) == -5000.0


def test_classify_feasibility_boundaries():
    assert calc.classify_feasibility(available_monthly_capacity=0.0, required_monthly_sip=1000.0) == "Highly Challenging"
    assert calc.classify_feasibility(available_monthly_capacity=-500.0, required_monthly_sip=1000.0) == "Highly Challenging"
    assert calc.classify_feasibility(available_monthly_capacity=10000.0, required_monthly_sip=10000.0) == "Achievable"
    assert calc.classify_feasibility(available_monthly_capacity=10000.0, required_monthly_sip=12500.0) == "Challenging"
    assert calc.classify_feasibility(available_monthly_capacity=10000.0, required_monthly_sip=12501.0) == "Highly Challenging"


def test_recommend_investment_category():
    assert "Short-Term" in calc.recommend_investment_category(1)
    assert "Short-Term" in calc.recommend_investment_category(3)
    assert "Medium-Term" in calc.recommend_investment_category(4)
    assert "Medium-Term" in calc.recommend_investment_category(7)
    assert "Long-Term" in calc.recommend_investment_category(8)
    assert "Long-Term" in calc.recommend_investment_category(15)


def test_calculate_car_financing():
    sip_amt, loan_amt = calc.calculate_car_financing(1000000.0)
    assert sip_amt == 800000.0
    assert loan_amt == 200000.0
