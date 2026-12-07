from datetime import datetime

import pytest
from pydantic import ValidationError

from models.jira_story import JiraIssueType, JiraStory


BASE_STORY = {
    "key": "AUTH-102",
    "summary": "User login",
    "description": "A registered user can log in.",
    "issue_type": "Story",
}


def test_lowercase_key_is_normalized_to_uppercase():
    story = JiraStory.model_validate({
        **BASE_STORY,
        "key": "auth-102",
    })
    assert story.key == "AUTH-102"


def test_key_leading_and_trailing_spaces_are_removed():
    story = JiraStory.model_validate({
        **BASE_STORY,
        "key": "  auth-102  ",
    })
    assert story.key == "AUTH-102"


@pytest.mark.parametrize("key", ["AUTH", "102", "LOGIN STORY"])
def test_invalid_jira_key_is_rejected(key):
    with pytest.raises(ValidationError):
        JiraStory.model_validate({**BASE_STORY, "key": key})


def test_none_description_becomes_empty_string():
    story = JiraStory.model_validate({
        **BASE_STORY,
        "description": None,
    })
    assert story.description == ""


def test_empty_acceptance_criteria_are_removed():
    story = JiraStory.model_validate({
        **BASE_STORY,
        "acceptance_criteria": ["  ", "", "Valid login"],
    })
    assert story.acceptance_criteria == ["Valid login"]


def test_empty_labels_are_removed():
    story = JiraStory.model_validate({
        **BASE_STORY,
        "labels": ["", "  ", "authentication"],
    })
    assert story.labels == ["authentication"]


def test_empty_components_are_removed():
    story = JiraStory.model_validate({
        **BASE_STORY,
        "components": [" ", "", "Identity"],
    })
    assert story.components == ["Identity"]


def test_whitespace_is_normalized():
    story = JiraStory.model_validate({
        **BASE_STORY,
        "summary": "  User   login  ",
        "description": "  Registered   users\ncan login.  ",
    })
    assert story.summary == "User login"
    assert story.description == "Registered users can login."


def test_iso_timestamp_is_parsed_as_datetime():
    story = JiraStory.model_validate({
        **BASE_STORY,
        "updated_at": "2026-12-07T10:30:00+05:30",
    })
    assert isinstance(story.updated_at, datetime)


def test_supported_issue_type_is_accepted():
    story = JiraStory.model_validate({
        **BASE_STORY,
        "issue_type": "Bug",
    })
    assert story.issue_type is JiraIssueType.BUG


def test_unsupported_issue_type_is_rejected():
    with pytest.raises(ValidationError):
        JiraStory.model_validate({
            **BASE_STORY,
            "issue_type": "Epic",
        })


def test_acceptance_criteria_order_is_preserved():
    story = JiraStory.model_validate({
        **BASE_STORY,
        "acceptance_criteria": ["First", "Second", "Third"],
    })
    assert story.acceptance_criteria == ["First", "Second", "Third"]
