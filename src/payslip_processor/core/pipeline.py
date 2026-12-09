from datetime import datetime
from pathlib import Path
import platform
import sys
from ..config.config import Employee
from ..writers.directories import PathConfig, output_folder_by_user, local_sharepoint_folder_by_user
from ..readers.excel_reader import user_input, load_excel_file
from ..security.password_protect_pdf import password_protect_pdfs
from ..generators.docx_generator import fill_placeholders_in_docx, docx_creation
from .employee_parser import get_details_per_employee, get_employee_block
from ..generators.pdf_converter import master_pdf_creation, batch_convert_docx_to_pdf, batch_convert_docx_to_pdf_on_win
from ..writers.write_files_into_local_sharepoint_folder import write_files_locally_in_sharepoint_folder


def get_input_file(
    input_excel_file_path: Path | None
) -> str | Path:
    """Get the Excel file path from the user if it was not provided."""

    if input_excel_file_path is None:
        return user_input()

    return input_excel_file_path


def get_output_folder() -> Path:
    """Get the output folder path from the user."""

    return output_folder_by_user()


def get_local_sharepoint_folder() -> Path:
    """Get the sharepoint local folder path from the user."""

    return local_sharepoint_folder_by_user()


def get_month_year(employee: Employee) -> datetime:
    """Get the month and year from the first employee processed."""

    return employee.get_atr("Month_year")


def create_employee_doc_per_emp(sheet, block, paths: PathConfig) -> Employee:
    """Create the DOCX file for one employee and return its Employee object."""
    employee_obj = Employee()

    filled_employee_obj = get_details_per_employee(sheet, block, employee_obj)
    placeholders_values = fill_placeholders_in_docx(filled_employee_obj)

    docx_creation(filled_employee_obj, paths, placeholders_values)

    return filled_employee_obj


def convert_on_windows(paths: PathConfig) -> None:
    """Convert with Word. COM must be started in every thread that uses it."""
    import pythoncom

    pythoncom.CoInitialize()
    try:
        batch_convert_docx_to_pdf_on_win(paths)
    finally:
        pythoncom.CoUninitialize()


def convert_docx_files_to_pdf(paths: PathConfig) -> None:
    """Convert every employee's DOCX file into its own PDF."""
    if platform.system() == "Windows":
        convert_on_windows(paths)
    else:
        batch_convert_docx_to_pdf(paths)


def create_master_pdf(paths: PathConfig, month_year: datetime) -> None:
    """Combine every employee's PDF into one big master PDF."""
    master_pdf_creation(
        paths,
        month_year.strftime("%B"),
        month_year.strftime("%Y"),
    )


def main(excel_file: Path, output_folder: Path, year_folder: Path) -> list[str]:
    """Create payslip PDFs from an Excel file."""

    sys.path.append("..")

    # input_excel_file_path = get_input_file(input_excel_file_path)

    # output_folder_path = get_output_folder()

    # local_sharepoint_folder_path = get_local_sharepoint_folder()

    paths = PathConfig(output_folder)

    paths.create_output_dir()

    sheet = load_excel_file(excel_file)

    employee_blocks = get_employee_block(
        sheet,
        "EMPLOYEE INFORMATION",
        "Net Salary Paid",
    )

    first_employee = None
    for block in employee_blocks:
        employee_obj = create_employee_doc_per_emp(sheet, block, paths)
        if first_employee is None:
            first_employee = employee_obj

    month_year = get_month_year(first_employee)

    convert_docx_files_to_pdf(paths)

    create_master_pdf(paths, month_year)

    password_protect_pdfs(paths)

    return write_files_locally_in_sharepoint_folder(paths, year_folder)