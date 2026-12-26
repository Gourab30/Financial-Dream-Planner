from src.schemas import ScenarioRequest


def compare(planner, request: ScenarioRequest):
    before = planner.calculate(request.baseline)
    after = planner.calculate(request.proposed)
    return dict(
        baseline=before,
        proposed=after,
        delta={
            k: round(after[k] - before[k], 2)
            for k in (
                "available_monthly_capacity",
                "total_required_monthly_sip",
                "overall_shortfall_or_surplus",
            )
        },
    )
