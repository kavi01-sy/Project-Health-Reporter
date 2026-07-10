import pandas as pd
from pathlib import Path


class DataLoader:
    """
    Automatically loads all Excel workbooks from the data folder.
    """

    def __init__(self, data_folder):
        self.data_folder = Path(data_folder)

    def load_all_projects(self):

        projects = []

        excel_files = list(self.data_folder.glob("*.xlsx"))

        print(f"\nFound {len(excel_files)} workbook(s).\n")

        for file in excel_files:

            print(f"Loading: {file.name}")

            sheets = pd.read_excel(file, sheet_name=None)

            project_sheet = None
            comments_sheet = None
            summary_sheet = None

            for sheet_name, df in sheets.items():

                lower = sheet_name.lower()

                if "comment" in lower:
                    comments_sheet = df

                elif "summary" in lower:
                    summary_sheet = df

                else:
                    project_sheet = df

            projects.append(
                {
                    "workbook_name": file.name,
                    "project_sheet": project_sheet,
                    "comments_sheet": comments_sheet,
                    "summary_sheet": summary_sheet,
                }
            )

            print(f"   Project Sheet : {project_sheet.shape}")
            print(f"   Comments      : {comments_sheet.shape}")
            print(f"   Summary       : {summary_sheet.shape}")

        return projects