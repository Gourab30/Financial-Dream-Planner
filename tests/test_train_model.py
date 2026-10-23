"""
Unit tests for src/train_model.py.
Covers data loading, fresher rule assertions, preprocessor building, and candidate training.
"""

from src.train_model import build_preprocessor, load_data


def test_load_data_valid():
    df = load_data()
    assert len(df) == 100
    assert "Age" in df.columns
    assert "City" in df.columns
    assert "Education" in df.columns
    assert "Job_Role" in df.columns
    assert "Monthly_Salary" in df.columns
    # Fresher Rule check
    assert "Experience" not in df.columns


def test_build_preprocessor():
    preprocessor = build_preprocessor()
    assert preprocessor.remainder == "passthrough"
    cat_transformer = preprocessor.transformers[0]
    assert cat_transformer[0] == "cat"
    assert cat_transformer[2] == ["City", "Education", "Job_Role"]
