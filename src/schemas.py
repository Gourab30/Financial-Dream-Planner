from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    model_validator
)


# Supported experience categories

ExperienceBand = Literal[
    "0-1 yrs",
    "2-3 yrs",
    "4-6 yrs",
    "7-10 yrs",
    "11-15 yrs",
    "16+ yrs"
]


# 1. Custom Financial Goal Schema

class CustomGoal(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    name: str = Field(
        min_length=1,
        max_length=80
    )

    cost_today: float = Field(
        ge=0.01,
        le=1e10,
        allow_inf_nan=False
    )

    years: int = Field(
        ge=1,
        le=50
    )

    current_savings: float = Field(
        default=0,
        ge=0,
        le=1e10,
        allow_inf_nan=False
    )

    inflate: bool = True


# 2. Financial Plan Request Schema

class PlanRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    # Personal information

    name: str | None = Field(
        default=None,
        max_length=100
    )

    age: int = Field(
        default=22,
        ge=18,
        le=65
    )

    city: str = Field(
        min_length=1,
        max_length=80
    )

    education: str = Field(
        default="B.Tech",
        max_length=100
    )

    job_role: str = Field(
        default="software-eng",
        max_length=100
    )

    experience_band: ExperienceBand = "0-1 yrs"


    # Financial profile

    actual_monthly_income: float | None = Field(
        default=None,
        gt=0,
        le=1e9,
        allow_inf_nan=False
    )

    estimated_take_home_percent: float = Field(
        default=80,
        gt=0,
        le=100,
        allow_inf_nan=False
    )

    monthly_expenses: float = Field(
        default=0,
        ge=0,
        le=1e9,
        allow_inf_nan=False
    )

    monthly_emi: float = Field(
        default=0,
        ge=0,
        le=1e9,
        allow_inf_nan=False
    )

    savings_percent: float = Field(
        default=20,
        gt=0,
        le=100,
        allow_inf_nan=False
    )


    # Financial assumptions

    expected_investment_return: float = Field(
        default=0.09,
        ge=0,
        le=0.30,
        allow_inf_nan=False
    )

    annual_inflation: float = Field(
        default=0.06,
        ge=0,
        le=0.25,
        allow_inf_nan=False
    )


    # Preset financial goals

    marriage_years: int | None = Field(
        default=None,
        ge=1,
        le=50
    )

    car_years: int | None = Field(
        default=None,
        ge=1,
        le=50
    )

    home_years: int | None = Field(
        default=None,
        ge=1,
        le=50
    )


    # Custom financial goals

    custom_goals: list[CustomGoal] = Field(
        default_factory=list,
        max_length=12
    )


    # User-defined goal costs

    preset_costs: dict[str, float] = Field(
        default_factory=dict
    )


    # Existing savings for preset goals

    preset_savings: dict[str, float] = Field(
        default_factory=dict
    )


    # Validate financial goals

    @model_validator(mode="after")
    def validate_goals(self):

        if not any([
            self.marriage_years,
            self.car_years,
            self.home_years,
            self.custom_goals
        ]):

            raise ValueError(
                "Select at least one financial goal."
            )

        valid_goals = [
            "Marriage",
            "New Car",
            "New Home"
        ]

        for mapping, minimum in [
            (self.preset_costs, 1),
            (self.preset_savings, 0)
        ]:

            for goal, amount in mapping.items():

                if goal not in valid_goals:

                    raise ValueError(
                        f"Unsupported goal: {goal}"
                    )

                if not minimum <= amount <= 1e10:

                    raise ValueError(
                        f"Invalid amount for {goal}"
                    )

        return self


# 3. Individual Goal Result Schema

class GoalResult(BaseModel):

    goal_type: str

    years: int

    base_cost_today: float

    future_cost: float

    current_savings: float

    required_monthly_sip: float

    allocated_monthly_sip: float

    projected_balance: float

    progress_percent: float

    recommended_category: str

    status: str

    cost_source: str


# 4. Complete Financial Plan Response

class PlanResponse(BaseModel):

    name: str | None

    predicted_monthly_salary: float | None

    actual_monthly_income: float | None

    budget_monthly_income: float

    salary_estimate: dict | None

    available_monthly_capacity: float

    monthly_expenses: float

    monthly_emi: float

    goals: list[GoalResult]

    total_required_monthly_sip: float

    overall_shortfall_or_surplus: float

    overall_status: str

    assumptions: dict

    projection: list[dict]

    ai_advisor_feedback: str | None = None


# 5. What-If Scenario Schema

class ScenarioRequest(BaseModel):

    baseline: PlanRequest

    proposed: PlanRequest