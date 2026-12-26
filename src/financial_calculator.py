from math import ceil, expm1, log1p
DEFAULT_ANNUAL_INFLATION = 0.06

DEFAULT_MAX_SIP_RATIO = 0.40

CHALLENGING_THRESHOLD = 1.25


class FinancialCalculator:


    # 1. Calculate future goal cost with inflation

    @staticmethod
    def calculate_future_goal_cost(
        base_cost: float,
        annual_inflation: float = DEFAULT_ANNUAL_INFLATION,
        years: int = 0
    ) -> float:

        if base_cost < 0:
            raise ValueError("Base cost cannot be negative")

        if years < 0:
            raise ValueError("Years cannot be negative")

        if annual_inflation < 0:
            raise ValueError("Inflation cannot be negative")

        future_cost = base_cost * (
            (1 + annual_inflation) ** years
        )

        return round(future_cost, 2)


    # 2. Calculate required monthly SIP

    @staticmethod
    def calculate_required_monthly_sip(
        target_amount: float,
        annual_return_rate: float,
        years: int
    ) -> float:

        if years <= 0:
            raise ValueError("Years must be positive")

        if target_amount < 0:
            raise ValueError("Target amount cannot be negative")

        if annual_return_rate < 0:
            raise ValueError("Return rate cannot be negative")

        months = years * 12

        monthly_rate = annual_return_rate / 12

        # Round up to the smallest payable SIP that reaches the target.
        # A fraction of a paisa can compound materially over long horizons.
        if monthly_rate == 0:
            factor = months
        else:
            factor = expm1(months * log1p(monthly_rate)) / monthly_rate * (1 + monthly_rate)
        paise = ceil(target_amount / factor * 100)
        # Avoid charging an extra paisa from floating-point division noise.
        if paise and (paise - 1) / 100 * factor >= target_amount:
            paise -= 1
        return paise / 100


    # 3. Check SIP feasibility

    @staticmethod
    def check_feasibility(
        projected_monthly_salary: float,
        required_monthly_sip: float,
        max_sip_ratio: float = DEFAULT_MAX_SIP_RATIO
    ):

        if projected_monthly_salary <= 0:

            raise ValueError(
                "Monthly salary must be positive"
            )

        sip_ratio = (
            required_monthly_sip
            / projected_monthly_salary
        )

        is_feasible = sip_ratio <= max_sip_ratio

        return (
            is_feasible,
            round(sip_ratio * 100, 2)
        )


    # 4. Calculate shortfall or surplus

    @staticmethod
    def calculate_shortfall(
        available_monthly_capacity: float,
        required_monthly_sip: float
    ) -> float:

        return round(
            required_monthly_sip
            - available_monthly_capacity,
            2
        )


    # 5. Classify goal feasibility

    @staticmethod
    def classify_feasibility(
        available_monthly_capacity: float,
        required_monthly_sip: float
    ) -> str:

        # Goal already funded
        if required_monthly_sip <= 0:

            return "Achievable"

        if available_monthly_capacity <= 0:

            return "Highly Challenging"

        ratio = (
            required_monthly_sip
            / available_monthly_capacity
        )

        if ratio <= 1.0:

            return "Achievable"

        elif ratio <= CHALLENGING_THRESHOLD:

            return "Challenging"

        else:

            return "Highly Challenging"


    # 6. Educational investment categories

    @staticmethod
    def recommend_investment_category(
        years: int
    ) -> str:

        if years <= 3:

            return (
                "Short-Term: "
                "Capital-preservation oriented category"
            )

        elif years <= 7:

            return (
                "Medium-Term: "
                "Diversified balanced category"
            )

        else:

            return (
                "Long-Term: "
                "Diversified growth-oriented category"
            )


    # 7. Calculate future balance

    @staticmethod
    def future_balance(
        initial: float,
        monthly: float,
        annual_rate: float,
        months: int
    ) -> float:

        if (
            initial < 0
            or monthly < 0
            or annual_rate < 0
            or months < 0
        ):

            raise ValueError(
                "Invalid investment parameters"
            )

        rate = annual_rate / 12

        # Handle zero return
        if rate == 0:

            return initial + monthly * months

        # Growth of existing savings
        initial_growth = (
            initial * (1 + rate) ** months
        )

        # Growth of monthly contributions
        monthly_growth = monthly * (
            expm1(months * log1p(rate)) / rate
        ) * (1 + rate)

        return initial_growth + monthly_growth


    # 8. Calculate monthly loan EMI

    @staticmethod
    def calculate_emi(
        principal: float,
        annual_rate: float,
        months: int
    ) -> float:

        if (
            principal <= 0
            or annual_rate < 0
            or months <= 0
        ):

            raise ValueError(
                "Invalid loan parameters"
            )

        monthly_rate = annual_rate / 12

        # Handle interest-free loan
        if monthly_rate == 0:

            return round(
                principal / months,
                2
            )

        emi = (
            principal * monthly_rate
            / (
                -expm1(-months * log1p(monthly_rate))
            )
        )

        return round(emi, 2)

    @staticmethod
    def calculate_car_financing(future_car_cost: float):
        """Legacy optional 80/20 example. Plans budget for the full car price."""
        return round(future_car_cost * 0.8, 2), round(future_car_cost * 0.2, 2)
