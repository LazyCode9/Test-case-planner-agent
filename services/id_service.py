import re


def next_test_case_number(
    story_id: str,
    existing_ids: set[str],
) -> int:
    pattern = re.compile(
        rf"^{re.escape(story_id)}-TC-(\d+)$"
    )

    existing_numbers = []

    for test_case_id in existing_ids:
        match = pattern.match(test_case_id)

        if match:
            existing_numbers.append(int(match.group(1)))

    return max(existing_numbers, default=0) + 1


def format_test_case_id(
    story_id: str,
    sequence_number: int,
) -> str:
    return f"{story_id}-TC-{sequence_number:03d}"