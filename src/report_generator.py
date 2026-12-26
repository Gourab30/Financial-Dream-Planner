from io import BytesIO
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4


def report(profile, p):
    stream = BytesIO()
    pdf = Canvas(stream, pagesize=A4)
    pdf.setTitle("DreamLedger | Goal plan")

    def line(y, text, size=10, x=36, bold=False):
        pdf.setFillColorRGB(0.05, 0.15, 0.24)
        pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        pdf.drawString(x, y, str(text))

    goals = p["goals"]
    for start in range(0, len(goals), 7):
        pdf.setFillColorRGB(0.03, 0.64, 0.48)
        pdf.rect(36, 794, 523, 5, fill=1, stroke=0)
        line(755, "DreamLedger   /   Financial plan", 21, bold=True)
        line(755, f"INR    /    {start // 7 + 1}", 10, 490)
        line(
            728,
            f"{(profile.name or 'Personal plan')[:48]}   /   {profile.city}   /   {'Estimated' if p['salary_estimate'] else 'Actual'} income",
        )
        gap = p["overall_shortfall_or_surplus"]
        for i, (title, value) in enumerate(
            [
                ("Monthly income", p["budget_monthly_income"]),
                ("Expenses", p["monthly_expenses"]),
                ("Loan EMI", p["monthly_emi"]),
                ("SIP capacity", p["available_monthly_capacity"]),
                ("Required SIP", p["total_required_monthly_sip"]),
                ("Shortfall" if gap > 0 else "Surplus", abs(gap)),
            ]
        ):
            x = 36 + i % 3 * 175
            line(690 - i // 3 * 48, title, 10, x)
            line(673 - i // 3 * 48, f"{value:,.2f}", 13, x, True)
        for i, g in enumerate(goals[start : start + 7]):
            y = 592 - 58 * i
            line(
                y,
                f"{g['goal_type'][:48]}    /    {g['years']} yr    /    {g['progress_percent']}% projected",
                10,
                bold=True,
            )
            line(
                y - 15,
                f"Today {g['base_cost_today']:,.2f}    |    Target {g['future_cost']:,.2f}    |    Saved {g['current_savings']:,.2f}",
                9,
            )
            line(
                y - 29,
                f"Required SIP {g['required_monthly_sip']:,.2f}    |    Allocated {g['allocated_monthly_sip']:,.2f}    |    Projected {g['projected_balance']:,.2f}",
                9,
            )
        line(165, "Assumptions and limitations", 11, bold=True)
        line(
            145,
            f"Savings {profile.savings_percent:g}%   /   Annual return {profile.expected_investment_return:.2%}   /   Inflation where enabled {profile.annual_inflation:.2%}",
        )
        line(127, p["assumptions"]["projection"], 9)
        line(
            109,
            "Educational projection. Returns and city costs are uncertain. Taxes and fees excluded.",
            9,
        )
        if p["salary_estimate"]:
            line(
                91,
                f"Uncertain advertised salary estimate. Budget assumes {profile.estimated_take_home_percent:g}% take-home.",
                9,
            )
        pdf.showPage()
    pdf.save()
    return stream.getvalue()
