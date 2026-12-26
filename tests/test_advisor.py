"""
Unit tests for src/advisor.py.
Covers Groq advisor commentary generation, empty API key fallback, API error handling, and request exceptions.
"""

from unittest.mock import MagicMock, patch

from src import advisor


def test_advisor_empty_api_key():
    with patch.object(advisor, "API_KEY", ""):
        note = advisor.get_advisor_note({"predicted_monthly_salary": 50000})
        assert "Groq API unavailable" in note
        assert "GROQ_API_KEY is empty" not in note


def test_advisor_success_200():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "choices": [{"message": {"content": "1. Build an emergency fund.\n2. Start SIP early.\n3. Review annually."}}]
    }

    with (
        patch.object(advisor, "API_KEY", "dummy_key"),
        patch("src.advisor.requests.post", return_value=mock_resp),
    ):
            note = advisor.get_advisor_note({
                "predicted_monthly_salary": 60000,
                "available_monthly_capacity": 12000,
                "total_required_monthly_sip": 15000,
                "overall_status": "Challenging"
            })
            assert "1. Build an emergency fund." in note


def test_advisor_api_error_response():
    mock_resp = MagicMock()
    mock_resp.status_code = 500
    mock_resp.text = "Internal Server Error"

    with (
        patch.object(advisor, "API_KEY", "dummy_key"),
        patch("src.advisor.requests.post", return_value=mock_resp),
    ):
            note = advisor.get_advisor_note({"predicted_monthly_salary": 50000})
            assert "Groq API unavailable" in note
            assert "Groq returned 500" not in note


def test_advisor_network_exception():
    with (
        patch.object(advisor, "API_KEY", "dummy_key"),
        patch("src.advisor.requests.post", side_effect=ConnectionError("Network down")),
    ):
            note = advisor.get_advisor_note({"predicted_monthly_salary": 50000})
            assert "Groq API unavailable" in note
            assert "Network down" not in note
