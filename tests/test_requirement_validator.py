from models.jira_story import JiraStory
from models.requirement_validation import RequirementStatus
from services.requirement_validator import validate_requirement


def make_story(**overrides):
    data = {
        "key": "AUTH-102",
        "summary": "User login with registered credentials",
        "description": (
            "Registered users can log in with their email and password. "
            "The login screen must reject invalid credentials and redirect "
            "valid users to the dashboard."
        ),
        "acceptance_criteria": [
            "Valid credentials are accepted.",
            "Invalid password is rejected.",
            "Unregistered email is rejected.",
        ],
        "priority": "High",
        "labels": ["authentication"],
        "components": ["Login"],
        "issue_type": "Story",
    }
    data.update(overrides)
    return JiraStory.model_validate(data)


def test_complete_story_is_sufficient():
    result = validate_requirement(make_story())
    assert result.status is RequirementStatus.SUFFICIENT


def test_complete_story_can_generate_test_cases():
    result = validate_requirement(make_story())
    assert result.can_generate_test_cases is True


def test_description_only_story_is_partially_sufficient():
    result = validate_requirement(make_story(
        acceptance_criteria=[],
    ))
    assert result.status is RequirementStatus.PARTIALLY_SUFFICIENT


def test_acceptance_criteria_only_story_can_continue():
    result = validate_requirement(make_story(
        description="",
        acceptance_criteria=["Valid credentials are accepted."],
    ))
    assert result.can_generate_test_cases is True


def test_story_without_description_or_criteria_is_insufficient():
    result = validate_requirement(make_story(
        description="",
        acceptance_criteria=[],
    ))
    assert result.status is RequirementStatus.INSUFFICIENT


def test_insufficient_story_cannot_generate_test_cases():
    result = validate_requirement(make_story(
        description="",
        acceptance_criteria=[],
    ))
    assert result.can_generate_test_cases is False


def test_missing_acceptance_criteria_produce_message():
    result = validate_requirement(make_story(
        acceptance_criteria=[],
    ))
    assert any("Acceptance criteria" in message for message in result.messages)


def test_missing_description_produces_message():
    result = validate_requirement(make_story(
        description="",
        acceptance_criteria=["Valid credentials are accepted."],
    ))
    assert any("description" in message.lower() for message in result.messages)


def test_missing_context_produces_message():
    result = validate_requirement(make_story(
        priority=None,
        labels=[],
        components=[],
    ))
    assert any("Additional context" in message for message in result.messages)


def test_short_description_receives_partial_points():
    result = validate_requirement(make_story(
        description="Users can log in.",
    ))
    assert 0 <= result.score <= 100
    assert any("lacks detail" in message for message in result.messages)


def test_one_or_two_acceptance_criteria_receive_partial_points():
    result = validate_requirement(make_story(
        acceptance_criteria=["Valid credentials are accepted."],
    ))
    assert any("Fewer than three" in message for message in result.messages)


def test_score_always_remains_in_range():
    result = validate_requirement(make_story())
    assert 0 <= result.score <= 100


def test_validator_is_deterministic():
    story = make_story()
    first = validate_requirement(story)
    second = validate_requirement(story)
    assert first == second
