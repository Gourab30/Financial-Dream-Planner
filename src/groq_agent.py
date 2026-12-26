"""Local language interface. Explicit Groq consent is handled by the API."""

import re
from src.goal_cost_lookup import GoalCostLookup
from src.planner import FinancialPlanner
from src.rag.rag_engine import RAGEngine


KNOWLEDGE_INTENT_KEYWORDS = [
    "why",
    "what is",
    "what's",
    "explain",
    "how does",
    "how is",
    "how do",
    "define",
    "meaning of",
    "tell me about",
]

# Very small, explicit prompt-injection guard: strip / refuse to follow any
# instruction-like phrases embedded in user input. The Agent's control flow
# below never lets user text change *which* tools are called or *how*
# calculations are performed, so even if this list misses a phrase, the
# worst case is a mis-classified intent - never a bypassed calculation.
INJECTION_PATTERNS = [
    r"ignore (all|any|previous|the) instructions",
    r"disregard (all|any|previous|the) instructions",
    r"reveal (the )?system prompt",
    r"you are now",
    r"act as (an? )?(?!fresher)",
    r"forget (all|everything|your rules)",
]

EDUCATION_KEYWORDS = [
    "b.tech",
    "btech",
    "b.e.",
    "be",
    "mba",
    "mca",
    "bca",
    "b.sc",
    "bsc",
    "m.sc",
    "msc",
    "m.tech",
    "mtech",
]
JOB_ROLE_KEYWORDS = [
    "software engineer",
    "web developer",
    "ui ux designer",
    "ux designer",
    "technical support engineer",
    "project coordinator",
    "qa engineer",
    "business analyst",
    "devops engineer",
]


class GroqAgent:
    def __init__(self):
        self.planner = FinancialPlanner()
        self.city_lookup = GoalCostLookup()
        self.rag = RAGEngine()

    # ---------- Prompt-injection guard ----------
    def _sanitize(self, text: str) -> str:
        cleaned = text
        for pattern in INJECTION_PATTERNS:
            cleaned = re.sub(
                pattern, "[blocked instruction]", cleaned, flags=re.IGNORECASE
            )
        return cleaned

    # ---------- Intent detection ----------
    def _detect_intent(self, text: str) -> str:
        lowered = text.lower()
        if any(kw in lowered for kw in KNOWLEDGE_INTENT_KEYWORDS):
            return "knowledge"
        if (
            re.search(r"\d+\s*(years?|yrs?)", lowered)
            or "plan" in lowered
            or "save" in lowered
        ):
            return "plan"
        return "unclear"

    # ---------- Entity extraction (regex, deterministic - no LLM guessing numbers) ----------
    def _extract_fields(self, text: str) -> dict:
        lowered = text.lower()
        fields = {}

        m = re.search(
            r"\bi[' ]?am\s+(\d{1,2})\b|\bage\s+(\d{1,2})\b|\b(\d{1,2})\s*(?:years?\s*old)\b",
            lowered,
        )
        if m:
            fields["age"] = int(next(g for g in m.groups() if g))

        for city in self.city_lookup.get_cities():
            if city.lower() in lowered:
                fields["city"] = city
                break

        for edu in EDUCATION_KEYWORDS:
            if edu in lowered:
                fields["education"] = (
                    edu.upper().replace("BTECH", "B.Tech").replace("BE", "B.E.")
                )
                break

        for role in JOB_ROLE_KEYWORDS:
            if role in lowered:
                fields["job_role"] = role.title()
                break

        m = re.search(r"marr(?:y|iage)[^\d]{0,15}(\d{1,2})\s*(?:years?|yrs?)", lowered)
        if m:
            fields["marriage_years"] = int(m.group(1))

        m = re.search(r"car[^\d]{0,15}(\d{1,2})\s*(?:years?|yrs?)", lowered)
        if m:
            fields["car_years"] = int(m.group(1))

        m = re.search(r"(?:home|house)[^\d]{0,15}(\d{1,2})\s*(?:years?|yrs?)", lowered)
        if m:
            fields["home_years"] = int(m.group(1))

        m = re.search(r"(\d{1,3})\s*%\s*(?:of my income|savings?|invest)?", lowered)
        if m:
            fields["savings_percent"] = float(m.group(1))

        return fields

    # ---------- Groq call (optional narration only, never computes numbers) ----------
    def enrich_plan(self, plan_data):
        from src.advisor import local_note

        return local_note(plan_data)

    # ---------- Main NL entry point ----------
    def handle_message(self, message: str) -> dict:
        safe_message = self._sanitize(message)
        intent = self._detect_intent(safe_message)

        if intent == "knowledge":
            rag_result = self.rag.answer(safe_message)
            if rag_result["grounded"]:
                return {
                    "intent": "knowledge",
                    "answer": rag_result["answer"],
                    "grounded": True,
                    "sources": rag_result["sources"],
                }
            return {
                "intent": "knowledge",
                "answer": rag_result["answer"],
                "grounded": False,
                "sources": [],
            }

        if intent == "plan":
            fields = self._extract_fields(safe_message)
            required = ["age", "city", "savings_percent"]
            missing = [f for f in required if f not in fields]
            if missing or not any(
                k in fields for k in ["marriage_years", "car_years", "home_years"]
            ):
                return {
                    "intent": "plan",
                    "error": "Could not extract enough information from the message.",
                    "extracted": fields,
                    "missing_or_needed": missing
                    + (
                        ["at least one goal timeline"]
                        if not any(
                            k in fields
                            for k in ["marriage_years", "car_years", "home_years"]
                        )
                        else []
                    ),
                }
            fields.setdefault("education", "B.Tech")
            fields.setdefault("job_role", "Software Engineer")
            try:
                plan = self.planner.generate_plan(
                    age=fields["age"],
                    city=fields["city"],
                    education=fields["education"],
                    job_role=fields["job_role"],
                    savings_percent=fields["savings_percent"],
                    marriage_years=fields.get("marriage_years"),
                    car_years=fields.get("car_years"),
                    home_years=fields.get("home_years"),
                )
            except ValueError as e:
                return {"intent": "plan", "error": str(e), "extracted": fields}
            plan["ai_advisor_feedback"] = self.enrich_plan(plan)
            return {"intent": "plan", "plan": plan, "extracted": fields}

        return {
            "intent": "unclear",
            "answer": (
                "I couldn't tell if you want a financial plan or an explanation. Try something "
                "like: 'I am 22, live in Bangalore, want to marry in 5 years, buy a car in 4 years "
                "and a home in 10 years, and save 20% of my income.'"
            ),
        }
