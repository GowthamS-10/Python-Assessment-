import csv
import json
import logging
from pathlib import Path
from typing import List, Optional, Union

import pymupdf
from openpyxl import Workbook, load_workbook


logging.basicConfig(level=logging.WARNING, format="%(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

employees: List[dict] = []


def salary_as_int(value: Union[int, str]) -> int:
    return int(value)


def read_file(path: Union[str, Path]) -> Optional[dict]:
    file_path = Path(path)
    try:
        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, dict) else None
    except FileNotFoundError:
        logger.error("File not found: %s", file_path.name)
    except json.JSONDecodeError as error:
        logger.error("Invalid JSON in %s: %s", file_path.name, error)
    return None


def find_employee(name: str) -> Optional[dict]:
    return next(
        (employee for employee in employees
         if employee.get("name", "").casefold() == name.casefold()),
        None,
    )


def extract_page_one(pdf_path: Path) -> Optional[str]:
    try:
        with pymupdf.open(pdf_path) as document:
            if document.page_count == 0:
                return ""
            return document[0].get_text()[:100]
    except (FileNotFoundError, pymupdf.FileDataError) as error:
        logger.error("Could not read PDF %s: %s", pdf_path.name, error)
        return None


def main() -> None:
    folder = Path(__file__).resolve().parent
    required_columns = {"name", "department", "salary"}
    invalid_files: List[str] = []

    for employees_path in (
        folder / "employees.csv",
        folder.parent / "employees.csv",
    ):
        if not employees_path.is_file():
            continue

        with employees_path.open("r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            missing_columns = required_columns.difference(
                reader.fieldnames or ()
            )
            if missing_columns:
                missing = ", ".join(sorted(missing_columns))
                logger.warning(
                    "Skipping %s: missing required columns: %s",
                    employees_path,
                    missing,
                )
                invalid_files.append(f"{employees_path} (missing: {missing})")
                continue

            employees.extend(dict(row) for row in reader)
            break
    else:
        if invalid_files:
            raise ValueError(
                "No valid employee CSV found; " + "; ".join(invalid_files)
            )
        raise FileNotFoundError(
            f"No employees.csv found in {folder} or {folder.parent}"
        )

    high_earners = [
        employee for employee in employees
        if salary_as_int(employee["salary"]) > 50000
    ]

    (folder / "employees.json").write_text(
        json.dumps({"employees": employees}, indent=2),
        encoding="utf-8",
    )

    fieldnames = list(employees[0].keys()) if employees else [
        "name", "department", "salary"
    ]
    with (folder / "high_earners.csv").open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(high_earners)

    print(
        f"Rows read: {len(employees)} | "
        f"High earners written: {len(high_earners)}"
    )

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Salary"
    sheet.append(["name", "department", "salary"])

    for employee in employees:
        sheet.append([
            employee["name"],
            employee["department"],
            salary_as_int(employee["salary"]),
        ])

    xlsx_path = folder / "salary.xlsx"
    workbook.save(xlsx_path)

    saved_workbook = load_workbook(xlsx_path, read_only=True, data_only=True)
    saved_sheet = saved_workbook["Salary"]
    rows_read_back = sum(
        1 for _ in saved_sheet.iter_rows(min_row=2, values_only=True)
    )
    saved_workbook.close()
    print(f"salary.xlsx created and read back: {rows_read_back} rows")

    # read_file logs errors; it does not print them.
    read_file(folder / "employees.json")
    read_file(folder / "missing.txt")

    pdf_files = list(folder.glob("*.pdf"))
    if pdf_files:
        preview = extract_page_one(pdf_files[0])
        if preview is not None:
            print(preview)


if __name__ == "__main__":
    main()
