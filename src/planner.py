from src.financial_calculator import FinancialCalculator
from src.goal_cost_lookup import GoalCostLookup
from src.salary_predictor import SalaryPredictor
from src.schemas import PlanRequest, PlanResponse, CustomGoal

GOAL_YEAR_FIELDS = {
    "Marriage": "marriage_years",
    "New Car": "car_years",
    "New Home": "home_years",
}


class FinancialPlanner:
    def __init__(self):
        self.calculator = FinancialCalculator()
        self.cost_lookup = GoalCostLookup()
        self.salary_predictor = SalaryPredictor()

    def generate_plan(
        self,
        age=22,
        city="",
        education="B.Tech",
        job_role="software-eng",
        savings_percent=20,
        expected_return=0.09,
        **kwargs,
    ):
        kwargs.setdefault("expected_investment_return", expected_return)
        return self.calculate(
            PlanRequest(
                age=age,
                city=city,
                education=education,
                job_role=job_role,
                savings_percent=savings_percent,
                **kwargs,
            )
        )

    def calculate(self, p: PlanRequest):
        c = self.calculator
        city = "Bangalore" if p.city.casefold() == "bengaluru" else p.city
        costs = self.cost_lookup.get_base_costs(city)
        estimate = None
        income = p.actual_monthly_income
        if income is None:
            estimate = self.salary_predictor.estimate(
                city, p.job_role, p.experience_band
            )
            income = round(
                estimate["monthly_salary"] * p.estimated_take_home_percent / 100, 2
            )
        capacity = round(
            max(
                0,
                min(
                    income * p.savings_percent / 100,
                    income - p.monthly_expenses - p.monthly_emi,
                ),
            ),
            2,
        )
        rate = p.expected_investment_return
        inputs = []
        for name, field in GOAL_YEAR_FIELDS.items():
            if years := getattr(p, field):
                inputs.append(
                    (
                        CustomGoal(
                            name=name,
                            years=years,
                            cost_today=p.preset_costs.get(name, costs[name]),
                            current_savings=p.preset_savings.get(name, 0),
                        ),
                        "Override" if name in p.preset_costs else "City average",
                    )
                )
        inputs.extend((g, "Custom") for g in p.custom_goals)
        goals = []
        needs = []
        for g, source in inputs:
            target = c.calculate_future_goal_cost(
                g.cost_today, p.annual_inflation if g.inflate else 0, g.years
            )
            remaining = max(
                0, target - c.future_balance(g.current_savings, 0, rate, 12 * g.years)
            )
            sip = c.calculate_required_monthly_sip(remaining, rate, g.years)
            needs.append(round(sip * 100))
            goals.append(
                dict(
                    goal_type=g.name,
                    years=g.years,
                    base_cost_today=g.cost_today,
                    current_savings=g.current_savings,
                    future_cost=target,
                    required_monthly_sip=sip,
                    cost_source=source,
                    recommended_category=c.recommend_investment_category(g.years),
                )
            )
        # Distribute whole paise by largest remainder, leaving any surplus free.
        total = sum(needs)
        budget = min(total, round(capacity * 100))
        shares = [divmod(n * budget, total or 1) for n in needs]
        amounts = [a for a, _ in shares]
        for i in sorted(range(len(goals)), key=lambda i: -shares[i][1])[
            : budget - sum(amounts)
        ]:
            amounts[i] += 1
        projection = []
        for year in range(max(g["years"] for g in goals) + 1):
            balance = paid = 0
            for goal, amount in zip(goals, amounts):
                months = 12 * min(year, goal["years"])
                initial = goal["current_savings"]
                value = c.future_balance(initial, amount / 100, rate, months)
                paid += initial + months * amount / 100
                balance += value
                if year == goal["years"]:
                    goal.update(
                        allocated_monthly_sip=amount / 100,
                        projected_balance=round(value, 2),
                        progress_percent=min(
                            100, round(100 * value / goal["future_cost"], 2)
                        ),
                        status=c.classify_feasibility(
                            amount / 100, goal["required_monthly_sip"]
                        ),
                    )
            projection.append(
                dict(year=year, balance=round(balance, 2), contributions=round(paid, 2))
            )
        return PlanResponse(
            name=p.name,
            actual_monthly_income=p.actual_monthly_income,
            predicted_monthly_salary=estimate and estimate["monthly_salary"],
            budget_monthly_income=income,
            salary_estimate=estimate,
            monthly_expenses=p.monthly_expenses,
            monthly_emi=p.monthly_emi,
            available_monthly_capacity=capacity,
            goals=goals,
            total_required_monthly_sip=total / 100,
            overall_shortfall_or_surplus=c.calculate_shortfall(capacity, total / 100),
            overall_status=c.classify_feasibility(capacity, total / 100),
            assumptions=dict(
                annual_inflation=p.annual_inflation,
                annual_return=rate,
                savings_percent=p.savings_percent,
                take_home_percent=p.estimated_take_home_percent if estimate else None,
                projection="Beginning-of-month SIP. Each balance freezes at its deadline. No reinvestment of freed SIPs.",
            ),
            projection=projection,
        ).model_dump()
