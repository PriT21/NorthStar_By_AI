from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str
    conversation_id: str = "default"


class AskResponse(BaseModel):
    answer: str


class ClearResponse(BaseModel):
    status: str
    conversation_id: str


class PolicyInfo(BaseModel):
    filename: str
    title: str


class PolicyListResponse(BaseModel):
    policies: list[PolicyInfo]


class PolicyUploadResponse(BaseModel):
    filename: str
    title: str
    chunks_added: int
    status: str


class MealAllowanceRequest(BaseModel):
    full_days: int = Field(ge=0)
    partial_days: int = Field(default=0, ge=0)
    international: bool = False


class ExpenseDeadlineRequest(BaseModel):
    trip_end_date: str
    submission_date: str


class ProratedLeaveRequest(BaseModel):
    months_remaining: int = Field(ge=1, le=12)


class LaptopRefreshRequest(BaseModel):
    issue_date: str
    current_date: str


class ConnectivityRequest(BaseModel):
    billed_inr: float = Field(ge=0)
    full_month_unpaid: bool = False


class ToolResponse(BaseModel):
    result: str
