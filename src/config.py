"""
Project Configuration
"""

# Required columns for validation
REQUIRED_COLUMNS = [
    "Project Name",
    "Task Name",
    "Status",
    "% Complete",
    "Start Date",
    "End Date",
    "Variance",
    "Critical ?",
    "At Risk?",
    "Status Comment",
    "Comments"
]

# Date columns to validate
DATE_COLUMNS = [
    "Start Date",
    "End Date",
    "Baseline Start",
    "Baseline Finish"
]