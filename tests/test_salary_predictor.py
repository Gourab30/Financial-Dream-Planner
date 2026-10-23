"""
Unit tests for src/salary_predictor.py.
Covers model loading, standard prediction, unseen categoricals, and non-negative clamping.
"""

import pytest

from src.salary_predictor import SalaryPredictor


def test_salary_predictor_missing_model_raises():
    with pytest.raises(FileNotFoundError, match="No trained model found"):
        SalaryPredictor(model_path="models/non_existent_model.pkl")


def test_predict_monthly_salary_valid():
    predictor = SalaryPredictor()
    salary = predictor.predict_monthly_salary(age=23, city="Bangalore", education="B.Tech", job_role="Software Engineer")
    assert isinstance(salary, float)
    assert salary > 0
    assert 25000 < salary < 85000


def test_predict_monthly_salary_unseen_categories():
    predictor = SalaryPredictor()
    # Unseen city, education, job role should be handled gracefully by OneHotEncoder(handle_unknown='ignore')
    salary = predictor.predict_monthly_salary(age=25, city="Gotham", education="PhD in Robotics", job_role="Quantum Architect")
    assert isinstance(salary, float)
    assert salary >= 0.0


def test_predict_monthly_salary_non_negative_clamp():
    predictor = SalaryPredictor()
    # Extreme edge input should never return a negative salary
    salary = predictor.predict_monthly_salary(age=1, city="Unknown", education="None", job_role="None")
    assert isinstance(salary, float)
    assert salary >= 0.0


def test_predict_monthly_salary_whitespace_handling():
    predictor = SalaryPredictor()
    s1 = predictor.predict_monthly_salary(age=24, city="Mumbai", education="MBA", job_role="Business Analyst")
    s2 = predictor.predict_monthly_salary(age=24, city=" Mumbai ", education=" MBA ", job_role=" Business Analyst ")
    assert s1 == s2
