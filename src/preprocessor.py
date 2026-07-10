import pandas as pd


class ProjectPreprocessor:
    """
    Standardizes project data before feature engineering.

    Responsibilities:
    - Trim whitespace
    - Standardize status values
    - Convert date columns
    - Convert numeric columns
    - Standardize Yes/No fields

    NOTE:
    This class does NOT fill missing values or guess data.
    """

    def preprocess(self, project):

        # Create a copy so the original data is preserved
        df = project["project_sheet"].copy()

        report = {
            "trimmed_strings": 0,
            "status_standardized": 0,
            "boolean_standardized": 0,
            "dates_converted": 0,
            "numeric_converted": 0
        }

        self._trim_strings(df, report)
        self._standardize_status(df, report)
        self._standardize_boolean_columns(df, report)
        self._convert_dates(df, report)
        self._convert_numeric(df, report)

        project["project_sheet"] = df

        return project, report

    # ---------------------------------------------
    # Trim whitespace from string columns
    # ---------------------------------------------

    def _trim_strings(self, df, report):

        for column in df.columns:

            if df[column].dtype == "object":

                before = df[column].copy()

                df[column] = df[column].astype(str).str.strip()

                changes = (before != df[column]).sum()

                report["trimmed_strings"] += int(changes)

    # ---------------------------------------------
    # Standardize Status column
    # ---------------------------------------------

    def _standardize_status(self, df, report):

        if "Status" not in df.columns:
            return

        mapping = {
            "completed": "Completed",
            "in progress": "In Progress",
            "not started": "Not Started",
            "on hold": "On Hold"
        }

        before = df["Status"].copy()

        df["Status"] = (
            df["Status"]
            .astype(str)
            .str.strip()
            .str.lower()
            .replace(mapping)
        )

        changes = (before != df["Status"]).sum()

        report["status_standardized"] = int(changes)

    # ---------------------------------------------
    # Standardize Yes/No columns
    # ---------------------------------------------

    def _standardize_boolean_columns(self, df, report):

        boolean_columns = [
            "At Risk?",
            "Critical ?",
            "On Hold?"
        ]

        mapping = {
            "yes": "Yes",
            "y": "Yes",
            "true": "Yes",
            "no": "No",
            "n": "No",
            "false": "No"
        }

        for column in boolean_columns:

            if column not in df.columns:
                continue

            before = df[column].copy()

            df[column] = (
                df[column]
                .astype(str)
                .str.strip()
                .str.lower()
                .replace(mapping)
            )

            changes = (before != df[column]).sum()

            report["boolean_standardized"] += int(changes)

    # ---------------------------------------------
    # Convert Date Columns
    # ---------------------------------------------

    def _convert_dates(self, df, report):

        date_columns = [
            "Start Date",
            "End Date",
            "Baseline Start",
            "Baseline Finish"
        ]

        for column in date_columns:

            if column not in df.columns:
                continue

            before_null = df[column].isna().sum()

            df[column] = pd.to_datetime(
                df[column],
                errors="coerce"
            )

            after_null = df[column].isna().sum()

            report["dates_converted"] += int(after_null - before_null)

    # ---------------------------------------------
    # Convert Numeric Columns
    # ---------------------------------------------

    def _convert_numeric(self, df, report):

        numeric_columns = [
            "% Complete",
            "Variance",
            "Duration",
            "Total Float"
        ]

        for column in numeric_columns:

            if column not in df.columns:
                continue

            before_null = df[column].isna().sum()

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

            after_null = df[column].isna().sum()

            report["numeric_converted"] += int(after_null - before_null)