# Payslip Processor

Turn one Excel workbook into payslips for every employee. The tool creates:

- a **password-protected PDF** for each employee, locked with their own PAN number
- an **unprotected PDF** and a **Word file** for each employee
- one **master PDF** containing every payslip
- a copy of each protected PDF in the employee's own **SharePoint folder**, which syncs to SharePoint online

It opens as a web page in your browser. Run it with the Windows `.exe` or with Docker.

## Option 1: Windows (.exe)

**Requirements:** Windows, Microsoft Word, and Google Chrome or Microsoft Edge.

1. Download `Payslip-Processor.exe` from the [latest release](../../releases/latest).
2. Double-click it. A terminal window opens. **Keep it open**.
3. Open **http://localhost:8000** in Chrome or Edge.
4. Follow [Using the app](#using-the-app).
5. Close the terminal window to stop the app.

If Windows shows "Windows protected your PC", click **More info → Run anyway**.

## Option 2: Docker

**Requirements:** Docker, and Google Chrome or Microsoft Edge.

1. Pull the image:

   ```
   docker pull aadityagupta077/payslip-processor:latest
   ```

2. Start the container:

   ```
   docker run --rm -p 127.0.0.1:8000:8000 aadityagupta077/payslip-processor:latest
   ```

3. Open **http://localhost:8000** in Chrome or Edge.
4. Follow [Using the app](#using-the-app).
5. Press `Ctrl+C` in the terminal to stop the app.

## Using the app

| Field | What to choose |
|---|---|
| **Select Excel File** | The workbook with the employee payslip data (`.xlsx`) |
| **Select Output Folder** | The folder where the generated files will be saved |
| **Select SharePoint Payslips Folder** | The local Payslips folder that contains the `Emp_...` folders |
| **Year folder name** | The year folder inside each employee folder, for example `2083-84` |

Click **Process** and wait for **Processed!**. Any employee whose payslip could not be placed in SharePoint is listed under the status line.

Allow the browser's request to write into each folder. Chrome does not allow selecting top-level folders such as Desktop, Documents or Downloads, so choose a folder inside them.

## SharePoint folder layout

Employee folders are matched by name. If two employees share a name, the ID in the folder name is checked.

```
Payslips/
├── Emp_11 - Rohit Sharma/
│   └── 2083-84/
│       └── May.pdf        ← the protected payslip is placed here
└── Emp_12 - Sulav Pokharel/
    └── 2083-84/
        └── May.pdf
```

OneDrive or SharePoint then syncs the new files online.

## Output

Everything is saved in an `Ultra Payslips` folder inside your output folder:

| Folder | Contents |
|---|---|
| `docx/` | Word file for each employee |
| `pdf/individual_pdfs/` | Unprotected PDF for each employee |
| `pdf/protected_individual_pdfs/` | PDFs protected with each employee's PAN |
| `pdf/master_pdf/` | One combined PDF, for example `Payslip - May 2026.pdf` |

## Development

```
pip install -r requirements.txt
cd src
python -m payslip_processor
```