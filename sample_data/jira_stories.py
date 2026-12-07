SUFFICIENT_STORY: dict[str, object] = {
    "key": " auth-102 ",
    "summary": "User login with registered credentials",
    "description": (
        "Registered users must be able to sign in with their email address "
        "and password. Successful login redirects the user to the dashboard "
        "and invalid credentials must be rejected."
    ),
    "acceptance_criteria": [
        "A registered user can log in with valid credentials.",
        "An invalid password displays an authentication error.",
        "An unregistered email displays an authentication error.",
    ],
    "priority": "High",
    "status": "In Progress",
    "labels": ["authentication", "login"],
    "components": ["Identity"],
    "issue_type": "Story",
    "updated_at": "2026-12-07T10:30:00+05:30",
}

PARTIAL_STORY: dict[str, object] = {
    "key": "AUTH-103",
    "summary": "Improve password validation",
    "description": (
        "The login form must validate password input and show a clear "
        "error when the password is not valid."
    ),
    "acceptance_criteria": [],
    "priority": "Medium",
    "status": "To Do",
    "labels": ["authentication"],
    "components": ["Login"],
    "issue_type": "Story",
    "updated_at": "2026-12-07T11:00:00+05:30",
}

INSUFFICIENT_STORY: dict[str, object] = {
    "key": "AUTH-104",
    "summary": "Improve login",
    "description": "",
    "acceptance_criteria": [],
    "priority": None,
    "status": None,
    "labels": [],
    "components": [],
    "issue_type": "Task",
    "updated_at": None,
}
