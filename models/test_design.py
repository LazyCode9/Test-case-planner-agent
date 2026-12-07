from enum import Enum

from pydantic import BaseModel, Field, field_validator


class ScenarioType(str, Enum):
    POSITIVE = "Positive"
    NEGATIVE = "Negative"
    VALIDATION = "Validation"
    EDGE = "Edge"


class Priority(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class TestCase(BaseModel):
    scenario_type: ScenarioType
    title: str = Field(min_length=5)
    objective: str = Field(min_length=5)
    priority: Priority
    preconditions: list[str] = Field(min_length=1)
    test_data: list[str] = Field(min_length=1)
    steps: list[str] = Field(min_length=1)
    expected_result: str = Field(min_length=5)
    requirement_reference: str = Field(min_length=1)
    automation_candidate: bool
    automation_reasoning: str = Field(min_length=5)
    assumptions: list[str] = Field(default_factory=list)

    @field_validator(
        "title",
        "objective",
        "expected_result",
        "requirement_reference",
        "automation_reasoning",
    )
    @classmethod
    def remove_extra_spaces(cls, value: str) -> str:
        return " ".join(value.split())


class StoryAnalysis(BaseModel):
    story_id: str = Field(pattern=r"^[A-Z][A-Z0-9]+-\d+$")
    story_summary: str = Field(min_length=5)
    module: str = Field(min_length=2)
    test_objective: str = Field(min_length=5)
    requirement_gaps: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    required_test_data: list[str] = Field(default_factory=list)


class TestDesign(BaseModel):
    story_analysis: StoryAnalysis
    test_cases: list[TestCase] = Field(min_length=1)