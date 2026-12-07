from openpyxl import load_workbook

from app import SAMPLE_TEST_DESIGN
from models.test_design import TestDesign
from services.excel_service import ExcelService, HEADERS, WORKSHEET_NAME


def test_append_test_design_creates_workbook_and_skips_duplicates(tmp_path):
    test_design = TestDesign.model_validate(SAMPLE_TEST_DESIGN)
    workbook_path = tmp_path / "test_cases.xlsx"
    service = ExcelService(workbook_path)

    first_result = service.append_test_design(test_design)

    assert first_result.generated_count == 5
    assert first_result.added_count == 5
    assert first_result.duplicate_count == 0
    assert workbook_path.exists()

    workbook = load_workbook(workbook_path)
    worksheet = workbook[WORKSHEET_NAME]
    assert [cell.value for cell in worksheet[1]] == HEADERS
    assert worksheet.max_row == 6
    assert worksheet["G2"].value == "Verify successful login for an active user"
    assert worksheet["H2"].value == "High"

    second_result = service.append_test_design(test_design)

    assert second_result.generated_count == 5
    assert second_result.added_count == 0
    assert second_result.duplicate_count == 5

    workbook = load_workbook(workbook_path)
    assert workbook[WORKSHEET_NAME].max_row == 6
