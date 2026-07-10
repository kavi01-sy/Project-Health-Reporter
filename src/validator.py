import pandas as pd
from src.config import REQUIRED_COLUMNS, DATE_COLUMNS


class ProjectValidator:
    """
    Validates project workbook and reports data quality issues.

    Note:
    This class DOES NOT modify the dataset.
    It only inspects the data and returns a validation report.
    """

    def validate(self, project):

        df = project["project_sheet"]

        report = {
            "workbook": project["workbook_name"],
            "rows": len(df),
            "columns": len(df.columns),

            "missing_columns": [],
            "missing_values": {},
            "duplicate_rows": 0,
            "duplicate_task_names": [],
            "invalid_dates": {},
            "invalid_completion": 0,

            "validation_status": "PASS"
        }

        self._check_required_columns(df, report)
        self._check_missing_values(df, report)
        self._check_duplicate_rows(df, report)
        self._check_duplicate_tasks(df, report)
        self._check_invalid_dates(df, report)
        self._check_completion(df, report)

        if report["missing_columns"]:
            report["validation_status"] = "FAIL"

        return report

    # -------------------------------------------------
    # Required Columns
    # -------------------------------------------------

    def _check_required_columns(self, df, report):

        for column in REQUIRED_COLUMNS:

            if column not in df.columns:
                report["missing_columns"].append(column)

    # -------------------------------------------------
    # Missing Values
    # -------------------------------------------------

    def _check_missing_values(self, df, report):

        for column in df.columns:

            missing = int(df[column].isna().sum())

            if missing > 0:
                report["missing_values"][column] = missing

    # -------------------------------------------------
    # Duplicate Rows
    # -------------------------------------------------

    def _check_duplicate_rows(self, df, report):

        report["duplicate_rows"] = int(df.duplicated().sum())

    # -------------------------------------------------
    # Duplicate Task Names
    # -------------------------------------------------

    def _check_duplicate_tasks(self, df, report):

        if "Task Name" not in df.columns:
            return

        duplicates = df[
            df.duplicated(subset=["Task Name"], keep=False)
        ]

        report["duplicate_task_names"] = (
            duplicates["Task Name"]
            .drop_duplicates()
            .tolist()
        )

    # -------------------------------------------------
    # Invalid Dates
    # -------------------------------------------------

    def _check_invalid_dates(self, df, report):

        for column in DATE_COLUMNS:

            if column not in df.columns:
                continue

            converted = pd.to_datetime(
                df[column],
                errors="coerce"
            )

            invalid = (
                converted.isna() &
                df[column].notna()
            ).sum()

            if invalid > 0:
                report["invalid_dates"][column] = int(invalid)

    # -------------------------------------------------
    # % Complete Validation
    # -------------------------------------------------

    def _check_completion(self, df, report):

        if "% Complete" not in df.columns:
            return

        numeric = pd.to_numeric(
            df["% Complete"],
            errors="coerce"
        )

        invalid = numeric[
            (numeric < 0) |
            (numeric > 100)
        ]

        report["invalid_completion"] = len(invalid)