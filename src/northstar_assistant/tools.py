from datetime import date, timedelta

from langchain_core.tools import tool


@tool
def calculate_meal_allowance(
    full_days: int, partial_days: int = 0, international: bool = False
) -> str:
    """Calculate total meal allowance for domestic (INR) or international (USD) travel."""
    if international:
        return f"USD {full_days * 45}"
    total_inr = (full_days * 1200) + (partial_days * 600)
    return f"INR {total_inr}"


@tool
def check_expense_deadline(trip_end_date: str, submission_date: str) -> str:
    """Check if an expense claim is on time or late (15 calendar days after trip end)."""
    deadline = date.fromisoformat(trip_end_date) + timedelta(days=15)
    submitted = date.fromisoformat(submission_date)
    status = "Late" if submitted > deadline else "On Time"
    return f"{status} (deadline: {deadline.isoformat()})"


@tool
def calculate_prorated_leave(months_remaining: int) -> float:
    """Calculate prorated annual leave days from remaining months in the calendar year."""
    return round(20 * (months_remaining / 12), 1)


@tool
def check_laptop_refresh(issue_date: str, current_date: str) -> str:
    """Check 4-year standard IT laptop refresh eligibility."""
    issued = date.fromisoformat(issue_date)
    current = date.fromisoformat(current_date)
    try:
        eligible_date = issued.replace(year=issued.year + 4)
    except ValueError:
        eligible_date = issued.replace(year=issued.year + 4, day=28)
    status = "Eligible" if current >= eligible_date else "Not Eligible"
    return f"{status} (refresh date: {eligible_date.isoformat()})"


@tool
def calculate_connectivity_reimbursement(
    billed_inr: float, full_month_unpaid: bool = False
) -> float:
    """Calculate monthly remote connectivity reimbursement (capped at INR 1,000)."""
    if full_month_unpaid:
        return 0.0
    return min(billed_inr, 1000.0)


NORTHSTAR_TOOLS = [
    calculate_meal_allowance,
    check_expense_deadline,
    calculate_prorated_leave,
    check_laptop_refresh,
    calculate_connectivity_reimbursement,
]
