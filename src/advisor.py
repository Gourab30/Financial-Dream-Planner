import os
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GROQ_API_KEY", "")
MODEL_NAME = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


def local_note(plan):
    gap = plan.get("overall_shortfall_or_surplus", 0)
    deficit = (
        plan.get("monthly_expenses", 0)
        + plan.get("monthly_emi", 0)
        - plan.get("budget_monthly_income", 0)
    )
    if deficit > 0:
        return f"Expenses and EMI exceed monthly income by INR {deficit:,.2f}. Review cash flow before adding contributions."
    if gap > 0:
        goals = plan.get("goals", [])
        largest = (
            max(goals, key=lambda g: g["required_monthly_sip"])["goal_type"]
            if goals
            else "your largest goal"
        )
        return f"Monthly funding gap is INR {gap:,.2f}. Try extending the timeline for {largest} in What-if and compare the required SIP."
    return f"Planned contributions fit your budget with INR {abs(gap):,.2f} of spare monthly capacity. Test a lower return to see how resilient the plan is."


def get_advisor_note(plan):
    fallback = "Groq API unavailable. " + local_note(plan)
    if not API_KEY:
        return fallback
    summary = {
        k: plan.get(k)
        for k in (
            "budget_monthly_income",
            "monthly_expenses",
            "monthly_emi",
            "available_monthly_capacity",
            "total_required_monthly_sip",
            "overall_shortfall_or_surplus",
        )
    }
    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": "Bearer " + API_KEY},
            timeout=12,
            json={
                "model": MODEL_NAME,
                "messages": [
                    {
                        "role": "user",
                        "content": f"Explain this monthly INR plan in three short educational tips. Positive gap means shortfall. Use only supplied figures. No calculations, guarantees or product recommendations. {summary}",
                    }
                ],
                "max_tokens": 500,
            },
        )
        if response.status_code == 200:
            return (
                response.json()["choices"][0]["message"]["content"].strip() or fallback
            )
    except (
        requests.RequestException,
        ConnectionError,
        ValueError,
        IndexError,
        KeyError,
        TypeError,
        AttributeError,
    ):
        pass
    return fallback
