from enum import Enum

from pydantic import BaseModel, Field


class RequirementStatus(str, Enum):
    SUFFICIENT = "Sufficient"
    PARTIALLY_SUFFICIENT = "Partially Sufficient"
    INSUFFICIENT = "Insufficient"


class RequirementValidationResult(BaseModel):
    status: RequirementStatus
    can_generate_test_cases: bool
    score: int = Field(ge=0, le=100)
    messages: list[str] = Field(default_factory=list)
