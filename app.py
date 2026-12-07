from pathlib import Path

from models.test_design import TestDesign
from models.jira_story import JiraStory
from services.requirement_validator import validate_requirement
from services.excel_service import ExcelService
from sample_data.jira_stories import  INSUFFICIENT_STORY


SAMPLE_TEST_DESIGN = {
    "story_analysis": {
        "story_id": "AUTH-102",
        "story_summary": "User login with registered credentials",
        "module": "Authentication",
        "test_objective": (
            "Verify login behaviour for registered and invalid users"
        ),
        "requirement_gaps": [
            "The maximum number of failed login attempts is not specified"
        ],
        "assumptions": [],
        "dependencies": [
            "Authentication service is available"
        ],
        "required_test_data": [
            "Active registered user",
            "Valid password",
            "Invalid password",
            "Unregistered email",
        ],
    },
    "test_cases": [
        {
            "scenario_type": "Positive",
            "title": "Login with valid registered credentials",
            "objective": "Verify successful login for an active user",
            "priority": "High",
            "preconditions": [
                "An active registered user account exists"
            ],
            "test_data": [
                "Valid registered email",
                "Valid password",
            ],
            "steps": [
                "Open the login page",
                "Enter the registered email",
                "Enter the valid password",
                "Select the Login button",
            ],
            "expected_result": (
                "The user is authenticated and redirected to the dashboard"
            ),
            "requirement_reference": "AC-1",
            "automation_candidate": True,
            "automation_reasoning": (
                "Login and redirection can be verified deterministically"
            ),
            "assumptions": [],
        },
        {
            "scenario_type": "Negative",
            "title": "Login with an incorrect password",
            "objective": "Verify login rejection for an incorrect password",
            "priority": "High",
            "preconditions": [
                "An active registered user account exists"
            ],
            "test_data": [
                "Valid registered email",
                "Incorrect password",
            ],
            "steps": [
                "Open the login page",
                "Enter the registered email",
                "Enter an incorrect password",
                "Select the Login button",
            ],
            "expected_result": (
                "An invalid-credentials message is displayed and "
                "the user remains on the login page"
            ),
            "requirement_reference": "AC-2",
            "automation_candidate": True,
            "automation_reasoning": (
                "The validation message and current page can be verified"
            ),
            "assumptions": [],
        },
        {
            "scenario_type": "Validation",
            "title": "Submit login form with an empty email",
            "objective": "Verify that email is required",
            "priority": "Medium",
            "preconditions": [
                "The login page is available"
            ],
            "test_data": [
                "Empty email",
                "Any password",
            ],
            "steps": [
                "Open the login page",
                "Leave the email field empty",
                "Enter a password",
                "Select the Login button",
            ],
            "expected_result": (
                "A required-field message is displayed for the email field "
                "and the login request is not submitted"
            ),
            "requirement_reference": "Unmapped",
            "automation_candidate": True,
            "automation_reasoning": (
                "Required-field validation can be verified in the UI"
            ),
            "assumptions": [
                "Email is a mandatory login field"
            ],
        },
        {
            "scenario_type": "Edge",
            "title": "Login using email with surrounding spaces",
            "objective": "Verify handling of spaces around the email value",
            "priority": "Low",
            "preconditions": [
                "An active registered user account exists"
            ],
            "test_data": [
                "Registered email with leading and trailing spaces",
                "Valid password",
            ],
            "steps": [
                "Open the login page",
                "Enter the registered email with surrounding spaces",
                "Enter the valid password",
                "Select the Login button",
            ],
            "expected_result": (
                "The application handles the spaces according to the "
                "approved email-normalization rule"
            ),
            "requirement_reference": "Unmapped",
            "automation_candidate": False,
            "automation_reasoning": (
                "The expected normalization rule must first be clarified"
            ),
            "assumptions": [],
        },
        {
    "scenario_type": "Validation",
    "title": "Submit login form with an empty password",
    "objective": "Verify that the password field is required",
    "priority": "Medium",
    "preconditions": [
        "The login page is available"
    ],
    "test_data": [
        "Valid registered email",
        "Empty password"
    ],
    "steps": [
        "Open the login page",
        "Enter a registered email",
        "Leave the password field empty",
        "Select the Login button"
    ],
    "expected_result": (
        "A required-field message is displayed for the "
        "password field and login is not submitted"
    ),
    "requirement_reference": "Unmapped",
    "automation_candidate": True,
    "automation_reasoning": (
        "Required-field validation can be verified in the UI"
    ),
    "assumptions": [
        "Password is a mandatory login field"
    ]
}
    ],
}


def run_excel_demo() -> None:
    test_design = TestDesign.model_validate(SAMPLE_TEST_DESIGN)
    workbook_path = Path(__file__).resolve().parent / "data" / "test_cases.xlsx"
    result = ExcelService(workbook_path).append_test_design(test_design)

    print(f"Story: {test_design.story_analysis.story_id}")
    print(f"Valid test cases: {len(test_design.test_cases)}")
    print(f"Excel file: {result.workbook_path.resolve()}")
    print(
        f"Generated: {result.generated_count} | "
        f"Added: {result.added_count} | "
        f"Duplicates skipped: {result.duplicate_count}"
    )


def run_jira_requirement_demo() -> None:
    story = JiraStory.model_validate(INSUFFICIENT_STORY)
    validation = validate_requirement(story)

    print(f"Jira key: {story.key}")
    print(f"Summary: {story.summary}")
    print(f"Acceptance criteria: {len(story.acceptance_criteria)}")
    print(f"Requirement status: {validation.status.value}")
    print(f"Requirement score: {validation.score}/100")
    print(
        "Test cases can be generated: "
        f"{validation.can_generate_test_cases}"
    )
    for message in validation.messages:
        print(f"- {message}")

    if not validation.can_generate_test_cases:
        print("Workflow stopped: insufficient testable requirement.")
    else:
        print("The story is ready for the future test-design stage.")


def main() -> None:
    run_jira_requirement_demo()


if __name__ == "__main__":
    main()