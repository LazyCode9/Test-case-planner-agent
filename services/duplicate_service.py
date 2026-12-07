import hashlib
import re

from models.test_design import TestCase


def normalize_text(value: str) -> str:
    normalized = value.lower().strip()
    normalized = re.sub(r"[^\w\s]", "", normalized)
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


def create_fingerprint(
    story_id: str,
    test_case: TestCase,
) -> str:
    fingerprint_source = "|".join(
        [
            normalize_text(story_id),
            normalize_text(test_case.scenario_type.value),
            normalize_text(test_case.title),
            normalize_text(test_case.expected_result),
        ]
    )

    return hashlib.sha256(
        fingerprint_source.encode("utf-8")
    ).hexdigest()