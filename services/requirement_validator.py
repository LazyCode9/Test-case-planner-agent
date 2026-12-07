from models.jira_story import JiraStory
from models.requirement_validation import (
    RequirementStatus,
    RequirementValidationResult,
)


def validate_requirement(story: JiraStory) -> RequirementValidationResult:
    messages: list[str] = []
    score = 0

    if len(story.summary) >= 10:
        score += 20
    else:
        score += 10
        messages.append(
            "The summary is shorter than 10 characters "
            "and lacks detail."
        )

    if len(story.description) >= 50:
        score += 30
    elif story.description:
        score += 15
        messages.append(
            "The description lacks detail; it is shorter than 50 characters."
        )
    else:
        messages.append("The story description is missing.")

    criteria_count = len(story.acceptance_criteria)
    if criteria_count >= 3:
        score += 40
    elif criteria_count > 0:
        score += 20
        messages.append(
            "Fewer than three acceptance criteria are available."
        )
    else:
        messages.append("Acceptance criteria are missing.")

    if story.priority or story.labels or story.components:
        score += 10
    else:
        messages.append(
            "Additional context is missing: priority, labels, "
            "and components are not available."
        )

    score = max(0, min(100, score))

    has_description = bool(story.description)
    has_acceptance_criteria = criteria_count > 0

    if not has_description and not has_acceptance_criteria:
        messages.append(
            "The workflow stopped because neither a usable description "
            "nor acceptance criteria are available."
        )
        return RequirementValidationResult(
            status=RequirementStatus.INSUFFICIENT,
            can_generate_test_cases=False,
            score=score,
            messages=messages,
        )

    if score < 75:
        return RequirementValidationResult(
            status=RequirementStatus.PARTIALLY_SUFFICIENT,
            can_generate_test_cases=True,
            score=score,
            messages=messages,
        )

    return RequirementValidationResult(
        status=RequirementStatus.SUFFICIENT,
        can_generate_test_cases=True,
        score=score,
        messages=messages,
    )
