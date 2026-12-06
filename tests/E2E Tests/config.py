from pathlib import Path


def find_employee_folders(payslips_folder: Path, year: str) -> list[str]:
    """List of names of the folders inside payslips_folder that contain a folder named year like '2083-84')."""
    emp_folders_list = []

    for emp_folder in sorted(payslips_folder.iterdir()):
        if emp_folder.is_dir() and (emp_folder / year).is_dir():
            emp_folders_list.append(emp_folder.name)

    return emp_folders_list


class Inputs:
    def __init__(self, excel_file, payslips_folder, year):
        self.excel_file = excel_file
        self.payslips_folder = payslips_folder
        self.year = year

    def get_employee_folders(self):
        """Get employee folders that contain the specified year folder like '2083-84'.
        Employee folders with only different year like '2082-83' will be skipped.
        Employee folders with '2083-84' and '2082-83' will be included."""
        return find_employee_folders(self.payslips_folder, self.year)

TESTS_FOLDER = Path(__file__).resolve().parent.parent

def ask_for_inputs() -> Inputs:
    """Load inputs automatically."""

    return Inputs(
        (TESTS_FOLDER / "data" / "Payslip May.xlsx"),
        (TESTS_FOLDER / "data" / "Payslips"),
        year = (TESTS_FOLDER / "data" / "Year.txt").read_text().strip()
    )