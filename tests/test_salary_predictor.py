"""
Unit tests for src/salary_predictor.py.
Covers model loading, standard prediction, unseen categoricals, and non-negative clamping.
"""

import pytest

from src.salary_predictor import SalaryPredictor


def test_salary_predictor_missing_model_raises():
    with pytest.raises(FileNotFoundError, match="Trained model missing"):
        SalaryPredictor(model_path="models/non_existent_model.pkl")


def test_predict_monthly_salary_valid():
    predictor = SalaryPredictor()
    salary = predictor.predict_monthly_salary(age=23, city="Bangalore", education="B.Tech", job_role="Software Engineer")
    assert isinstance(salary, float)
    assert salary > 0
    assert 25000 < salary < 85000


def test_predict_monthly_salary_unseen_categories():
    predictor = SalaryPredictor()
    with pytest.raises(ValueError):
        predictor.estimate("Gotham","software-eng")

def test_salary_interval():
    result=SalaryPredictor().estimate("Bangalore","Software Engineer")
    assert 0<=result["lower"]<=result["monthly_salary"]<=result["upper"]

def test_predict_monthly_salary_whitespace_handling():
    predictor = SalaryPredictor()
    s1 = predictor.predict_monthly_salary(age=24, city="Mumbai", education="MBA", job_role="Business Analyst")
    s2 = predictor.predict_monthly_salary(age=24, city=" Mumbai ", education=" MBA ", job_role=" Business Analyst ")
    assert s1 == s2
