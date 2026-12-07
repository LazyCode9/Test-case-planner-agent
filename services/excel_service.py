from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Final

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from models.test_design import TestCase, TestDesign
from services.duplicate_service import create_fingerprint
from services.id_service import (
    format_test_case_id,
    next_test_case_number,
)


WORKSHEET_NAME: Final[str] = "Test Cases"

HEADERS: Final[list[str]] = [
    "Story ID",
    "Story Summary",
    "Test Case ID",
    "Module",
    "Scenario Type",
    "Test Case Title",
    "Objective",
    "Priority",
    "Preconditions",
    "Test Data",
    "Test Steps",
    "Expected Result",
    "Requirement Reference",
    "Automation Candidate",
    "Automation Reasoning",
    "Requirement Gaps",
    "Assumptions",
    "Review Status",
    "Generated At",
    "Fingerprint",
]

HEADER_FILL = PatternFill(
    fill_type="solid",
    fgColor="1F4E78",
)

HEADER_FONT = Font(
    color="FFFFFF",
    bold=True,
)

HEADER_ALIGNMENT = Alignment(
    horizontal="center",
    vertical="center",
    wrap_text=True,
)

BODY_ALIGNMENT = Alignment(
    vertical="top",
    wrap_text=True,
)


class ExcelWriteResult:
    """
    Contains the result of an Excel write operation.
    """

    def __init__(
        self,
        generated_count: int,
        added_count: int,
        duplicate_count: int,
        workbook_path: Path,
        added_ids: list[str] | None = None,
    ) -> None:
        self.generated_count = generated_count
        self.added_count = added_count
        self.duplicate_count = duplicate_count
        self.workbook_path = workbook_path
        self.added_ids = added_ids or []


class ExcelService:
    def __init__(self, workbook_path: str | Path) -> None:
        self.workbook_path = Path(workbook_path)

    def append_test_design(
        self,
        test_design: TestDesign,
    ) -> ExcelWriteResult:
        """
        Append non-duplicate test cases from a TestDesign object.

        Existing rows are never overwritten or deleted.
        """

        workbook, worksheet = self._open_or_create_workbook()

        existing_ids = self._read_existing_values(
            worksheet=worksheet,
            column_name="Test Case ID",
        )

        existing_fingerprints = self._read_existing_values(
            worksheet=worksheet,
            column_name="Fingerprint",
        )

        story = test_design.story_analysis
        generated_count = len(test_design.test_cases)

        added_count = 0
        duplicate_count = 0
        added_ids: list[str] = []

        sequence_number = next_test_case_number(
            story_id=story.story_id,
            existing_ids=existing_ids,
        )

        for test_case in test_design.test_cases:
            fingerprint = create_fingerprint(
                story_id=story.story_id,
                test_case=test_case,
            )

            if fingerprint in existing_fingerprints:
                duplicate_count += 1
                continue

            test_case_id = format_test_case_id(
                story_id=story.story_id,
                sequence_number=sequence_number,
            )

            row = self._build_row(
                test_design=test_design,
                test_case=test_case,
                test_case_id=test_case_id,
                fingerprint=fingerprint,
            )

            worksheet.append(row)

            existing_ids.add(test_case_id)
            existing_fingerprints.add(fingerprint)
            added_ids.append(test_case_id)

            sequence_number += 1
            added_count += 1

        self._format_worksheet(worksheet)
        self._save_workbook_safely(workbook)

        return ExcelWriteResult(
            generated_count=generated_count,
            added_count=added_count,
            duplicate_count=duplicate_count,
            workbook_path=self.workbook_path,
            added_ids=added_ids,
        )

    def _open_or_create_workbook(
        self,
    ) -> tuple[Workbook, Worksheet]:
        """
        Open the existing workbook or create a new workbook.
        """

        self.workbook_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        if self.workbook_path.exists():
            workbook = load_workbook(self.workbook_path)

            if WORKSHEET_NAME in workbook.sheetnames:
                worksheet = workbook[WORKSHEET_NAME]
            else:
                worksheet = workbook.create_sheet(WORKSHEET_NAME)
                self._create_headers(worksheet)

            self._validate_headers(worksheet)

            return workbook, worksheet

        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = WORKSHEET_NAME

        self._create_headers(worksheet)

        return workbook, worksheet

    @staticmethod
    def _create_headers(worksheet: Worksheet) -> None:
        """
        Add the expected headers to a new worksheet.
        """

        worksheet.append(HEADERS)

        for cell in worksheet[1]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
            cell.alignment = HEADER_ALIGNMENT

        worksheet.row_dimensions[1].height = 30

    @staticmethod
    def _validate_headers(worksheet: Worksheet) -> None:
        """
        Ensure the existing workbook contains the expected headers.

        This prevents data from being written into incorrect columns.
        """

        existing_headers = [
            cell.value
            for cell in worksheet[1]
            if cell.value is not None
        ]

        if not existing_headers:
            ExcelService._create_headers(worksheet)
            return

        if existing_headers != HEADERS:
            raise ValueError(
                "The Excel worksheet headers do not match the "
                "expected test-case repository format.\n"
                f"Expected: {HEADERS}\n"
                f"Found: {existing_headers}"
            )

    @staticmethod
    def _read_existing_values(
        worksheet: Worksheet,
        column_name: str,
    ) -> set[str]:
        """
        Read all non-empty values from a named column.
        """

        try:
            column_index = HEADERS.index(column_name) + 1
        except ValueError as error:
            raise ValueError(
                f"Column '{column_name}' is not defined "
                "in the Excel headers."
            ) from error

        values: set[str] = set()

        for row_number in range(2, worksheet.max_row + 1):
            value = worksheet.cell(
                row=row_number,
                column=column_index,
            ).value

            if value is not None:
                normalized_value = str(value).strip()

                if normalized_value:
                    values.add(normalized_value)

        return values

    @staticmethod
    def _build_row(
        test_design: TestDesign,
        test_case: TestCase,
        test_case_id: str,
        fingerprint: str,
    ) -> list[str]:
        """
        Convert one TestCase object into an Excel row.
        """

        story = test_design.story_analysis

        return [
            story.story_id,
            story.story_summary,
            test_case_id,
            story.module,
            test_case.scenario_type.value,
            test_case.title,
            test_case.objective,
            test_case.priority.value,
            ExcelService._join_list(test_case.preconditions),
            ExcelService._join_list(test_case.test_data),
            ExcelService._format_steps(test_case.steps),
            test_case.expected_result,
            test_case.requirement_reference,
            "Yes" if test_case.automation_candidate else "No",
            test_case.automation_reasoning,
            ExcelService._join_list(story.requirement_gaps),
            ExcelService._join_list(
                story.assumptions + test_case.assumptions
            ),
            "Draft",
            datetime.now().astimezone().strftime(
                "%Y-%m-%d %H:%M:%S %z"
            ),
            fingerprint,
        ]

    @staticmethod
    def _join_list(values: list[str]) -> str:
        """
        Convert a list into a readable multiline Excel value.
        """

        cleaned_values = [
            value.strip()
            for value in values
            if value and value.strip()
        ]

        if not cleaned_values:
            return "None"

        return "\n".join(
            f"• {value}"
            for value in cleaned_values
        )

    @staticmethod
    def _format_steps(steps: list[str]) -> str:
        """
        Convert test steps into a numbered multiline value.
        """

        cleaned_steps = [
            step.strip()
            for step in steps
            if step and step.strip()
        ]

        return "\n".join(
            f"{index}. {step}"
            for index, step in enumerate(
                cleaned_steps,
                start=1,
            )
        )

    @staticmethod
    def _format_worksheet(worksheet: Worksheet) -> None:
        """
        Apply formatting to the repository worksheet.
        """

        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

        column_widths = {
            "A": 14,   # Story ID
            "B": 32,   # Story Summary
            "C": 20,   # Test Case ID
            "D": 20,   # Module
            "E": 16,   # Scenario Type
            "F": 40,   # Test Case Title
            "G": 42,   # Objective
            "H": 12,   # Priority
            "I": 38,   # Preconditions
            "J": 38,   # Test Data
            "K": 55,   # Test Steps
            "L": 55,   # Expected Result
            "M": 22,   # Requirement Reference
            "N": 20,   # Automation Candidate
            "O": 50,   # Automation Reasoning
            "P": 45,   # Requirement Gaps
            "Q": 45,   # Assumptions
            "R": 16,   # Review Status
            "S": 24,   # Generated At
            "T": 18,   # Fingerprint
        }

        for column_letter, width in column_widths.items():
            worksheet.column_dimensions[column_letter].width = width

        for cell in worksheet[1]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
            cell.alignment = HEADER_ALIGNMENT

        worksheet.row_dimensions[1].height = 30

        for row in worksheet.iter_rows(
            min_row=2,
            max_row=worksheet.max_row,
            min_col=1,
            max_col=len(HEADERS),
        ):
            for cell in row:
                cell.alignment = BODY_ALIGNMENT

        fingerprint_column = get_column_letter(
            HEADERS.index("Fingerprint") + 1
        )

        # The fingerprint is required internally, but users
        # normally do not need to see the full SHA-256 value.
        worksheet.column_dimensions[
            fingerprint_column
        ].hidden = True

    def _save_workbook_safely(
        self,
        workbook: Workbook,
    ) -> None:
        """
        Save to a temporary file before replacing the main workbook.

        This reduces the chance of corrupting the existing workbook
        if the write fails partway through.
        """

        temporary_path = self.workbook_path.with_name(
            f"{self.workbook_path.stem}.tmp.xlsx"
        )

        try:
            workbook.save(temporary_path)
            os.replace(temporary_path, self.workbook_path)

        except PermissionError as error:
            if temporary_path.exists():
                temporary_path.unlink()

            raise PermissionError(
                f"Could not update '{self.workbook_path}'. "
                "Close the workbook in Microsoft Excel and try again."
            ) from error

        except Exception:
            if temporary_path.exists():
                temporary_path.unlink()

            raise