import pymupdf, subprocess
from ..writers.directories import PathConfig
from pathlib import Path
from docx2pdf import convert

def get_docx_files(docx_dir: Path) -> list[Path]:
    """Return all DOCX files in the specified directory, excluding temporary files."""
    return [
        path
        for path in docx_dir.iterdir()
        if path.suffix.lower() == ".docx"
        and not path.name.startswith("~$")
    ]


def build_libreoffice_command(
    docx_files: list[Path],
    output_dir: Path,
) -> list[str]:
    """Build the LibreOffice command used to convert DOCX files to PDF."""
    return [
        "libreoffice",
        "-env:UserInstallation=file:///tmp/lo_profile",
        "--headless",
        "--convert-to",
        "pdf",
        "--outdir",
        str(output_dir),
        *[str(path) for path in docx_files],
    ]


def convert_docx_files(
    docx_files: list[Path],
    output_dir: Path,
) -> subprocess.CompletedProcess[str]:
    """Convert the provided DOCX files to PDF using LibreOffice."""
    command = build_libreoffice_command(docx_files, output_dir)

    return subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
    )


def batch_convert_docx_to_pdf(paths: PathConfig) -> None:
    """Batch convert DOCX files from the configured output directory to PDF files."""

    docx_dir = Path(paths.output_docs_folder_path)
    output_dir = Path(paths.individual_pdfs_folder_path)

    docx_files = get_docx_files(docx_dir)

    if not docx_files:
        return

    try:
        convert_docx_files(docx_files, output_dir)
        print(f"Successfully converted {len(docx_files)} files.")
    except subprocess.CalledProcessError as e:
        print(f"Batch conversion failed. Error: {e.stderr}")
    except Exception as e:
        print(f"An error occurred: {e}")


def batch_convert_docx_to_pdf_on_win(paths: PathConfig) -> None:
    """Batch convert DOCX files from the configured output directory to PDF files on Windows."""

    docx_dir = Path(paths.output_docs_folder_path)
    output_dir = Path(paths.individual_pdfs_folder_path)

    try:
        convert(docx_dir, output_dir)
    except Exception:
        import traceback
        traceback.print_exc()


def get_pdf_files(pdf_folder: Path) -> list[Path]:
    """Return all PDF files in the specified directory."""
    return [
        pdf
        for pdf in pdf_folder.iterdir()
        if pdf.suffix.lower() == ".pdf"
    ]


def create_master_pdf() -> pymupdf.Document:
    """Create and return a new empty PDF document."""
    return pymupdf.open()


def append_pdf(
    master_pdf: pymupdf.Document,
    pdf_path: Path,
) -> None:  
    """Append the pages from a PDF file to the master PDF document."""
    with pymupdf.open(pdf_path) as pdf:
        master_pdf.insert_pdf(pdf)


def create_master_pdf_path(
    master_pdf_folder: Path,
    month: str,
    year: int,
) -> Path:
    """Create the output path for the master PDF using the specified month and year."""
    return master_pdf_folder / f"Payslip - {month} {year}.pdf"


def save_master_pdf(
    master_pdf: pymupdf.Document,
    output_path: Path,
) -> None:
    """Save the master PDF document to the specified output path."""
    master_pdf.save(output_path)


def master_pdf_creation(
    paths: PathConfig,
    month: str,
    year: int,
) -> None:
    """Create a master PDF by combining all individual PDF files."""
    individual_pdfs_folder = Path(paths.individual_pdfs_folder_path)
    master_pdf_folder = Path(paths.master_pdf_folder_path)

    pdf_files = get_pdf_files(individual_pdfs_folder)
    master_pdf = create_master_pdf()

    for pdf_path in pdf_files:
        append_pdf(master_pdf, pdf_path)

    output_path = create_master_pdf_path(master_pdf_folder, month, year)

    save_master_pdf(master_pdf, output_path)
    master_pdf.close()