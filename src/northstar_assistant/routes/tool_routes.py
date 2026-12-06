from fastapi import APIRouter, HTTPException

from northstar_assistant.schemas.api_schemas import (
    ConnectivityRequest,
    ExpenseDeadlineRequest,
    LaptopRefreshRequest,
    MealAllowanceRequest,
    ProratedLeaveRequest,
    ToolResponse,
)
from northstar_assistant.tools import (
    calculate_connectivity_reimbursement,
    calculate_meal_allowance,
    calculate_prorated_leave,
    check_expense_deadline,
    check_laptop_refresh,
)

router = APIRouter(prefix="/tools", tags=["tools"])


def _run_tool(tool_fn, payload: dict) -> ToolResponse:
    try:
        result = tool_fn.invoke(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return ToolResponse(result=str(result))


@router.post("/meal-allowance", response_model=ToolResponse)
def meal_allowance_tool(req: MealAllowanceRequest):
    return _run_tool(calculate_meal_allowance, req.model_dump())


@router.post("/expense-deadline", response_model=ToolResponse)
def expense_deadline_tool(req: ExpenseDeadlineRequest):
    return _run_tool(check_expense_deadline, req.model_dump())


@router.post("/prorated-leave", response_model=ToolResponse)
def prorated_leave_tool(req: ProratedLeaveRequest):
    out = calculate_prorated_leave.invoke(req.model_dump())
    return ToolResponse(result=f"{out} days")


@router.post("/laptop-refresh", response_model=ToolResponse)
def laptop_refresh_tool(req: LaptopRefreshRequest):
    return _run_tool(check_laptop_refresh, req.model_dump())


@router.post("/connectivity", response_model=ToolResponse)
def connectivity_tool(req: ConnectivityRequest):
    out = calculate_connectivity_reimbursement.invoke(req.model_dump())
    return ToolResponse(result=f"INR {out:.2f}")
