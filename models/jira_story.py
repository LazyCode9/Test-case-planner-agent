from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, field_validator


class JiraIssueType(str, Enum):
    STORY = "Story"
    TASK = "Task"
    BUG = "Bug"


class JiraStory(BaseModel):
    key: str
    summary: str = Field(min_length=3, max_length=255)
    description: str = ""
    acceptance_criteria: list[str] = Field(default_factory=list)
    priority: str | None = None
    status: str | None = None
    labels: list[str] = Field(default_factory=list)
    components: list[str] = Field(default_factory=list)
    issue_type: JiraIssueType
    updated_at: datetime | None = None

    @field_validator("key", mode="before")
    @classmethod
    def normalize_key(cls, value: object) -> str:
        if not isinstance(value, str):
            raise ValueError("Jira key must be a string")

        normalized = value.strip().upper()
        if not cls._is_valid_key(normalized):
            raise ValueError(
                "Jira key must contain a project prefix, hyphen, "
                "and numeric issue number"
            )
        return normalized

    @staticmethod
    def _is_valid_key(value: str) -> bool:
        import re

        return re.fullmatch(r"[A-Z][A-Z0-9]*-\d+", value) is not None

    @field_validator("summary")
    @classmethod
    def normalize_summary(cls, value: str) -> str:
        return " ".join(value.split())

    @field_validator("description", mode="before")
    @classmethod
    def normalize_description(cls, value: object) -> str:
        if value is None:
            return ""
        if not isinstance(value, str):
            raise ValueError("Description must be a string")
        return " ".join(value.split())

    @field_validator(
        "acceptance_criteria",
        "labels",
        "components",
        mode="before",
    )
    @classmethod
    def normalize_string_list(cls, value: object) -> list[str]:
        if value is None:
            return []
        if not isinstance(value, list):
            raise ValueError("Expected a list of strings")

        cleaned: list[str] = []
        for item in value:
            if not isinstance(item, str):
                continue
            normalized = item.strip()
            if normalized:
                cleaned.append(normalized)
        return cleaned

    @field_validator("priority", "status", mode="before")
    @classmethod
    def normalize_optional_text(cls, value: object) -> str | None:
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError("Optional text fields must be strings")
        normalized = value.strip()
        return normalized or None
