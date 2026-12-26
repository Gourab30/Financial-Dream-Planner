"""
Unit tests for src/goal_cost_lookup.py.
Covers city lookup, case-insensitivity, unknown cities, unknown goals, and missing dataset handling.
"""

import pytest

from src.goal_cost_lookup import GoalCostLookup


def test_goal_cost_lookup_missing_file_raises():
    with pytest.raises(FileNotFoundError, match="City/goal cost dataset not found"):
        GoalCostLookup(csv_path="non_existent_path.csv")


def test_get_cities_sorted():
    lookup = GoalCostLookup()
    cities = lookup.get_cities()
    assert isinstance(cities, list)
    assert len(cities) > 0
    assert cities == sorted(cities)
    assert "Bangalore" in cities
    assert "Mumbai" in cities


def test_get_base_costs_valid():
    lookup = GoalCostLookup()
    costs = lookup.get_base_costs("Bangalore")
    assert "Marriage" in costs
    assert "New Car" in costs
    assert "New Home" in costs
    assert costs["Marriage"] > 0
    assert costs["New Car"] > 0
    assert costs["New Home"] > 0


def test_get_base_costs_case_insensitive():
    lookup = GoalCostLookup()
    costs_exact = lookup.get_base_costs("Bangalore")
    costs_lower = lookup.get_base_costs("bangalore")
    costs_spaced = lookup.get_base_costs("  Bangalore  ")
    assert costs_exact == costs_lower == costs_spaced


def test_get_base_costs_unknown_city_raises():
    lookup = GoalCostLookup()
    with pytest.raises(ValueError, match="Unknown city 'Atlantis'"):
        lookup.get_base_costs("Atlantis")


def test_get_base_cost_for_goal_valid():
    lookup = GoalCostLookup()
    marriage_cost = lookup.get_base_cost_for_goal("Delhi", "Marriage")
    assert isinstance(marriage_cost, float)
    assert marriage_cost > 0


def test_get_base_cost_for_goal_unknown_goal_raises():
    lookup = GoalCostLookup()
    with pytest.raises(ValueError, match="Unknown goal_type 'World Tour'"):
        lookup.get_base_cost_for_goal("Delhi", "World Tour")
