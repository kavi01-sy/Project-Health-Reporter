import pandas as pd
import numpy as np


class FeatureEngineer:
    """
    Converts cleaned project data into business features
    that will later be used by the Health Engine.
    """

    def generate_features(self, project):

        df = project["project_sheet"].copy()

        comments = project.get("comments_sheet", pd.DataFrame())

        return {
            "schedule": self._schedule_features(df),
            "execution": self._execution_features(df),
            "milestone": self._milestone_features(df),
            "risk": self._risk_features(df),
            "stakeholder": self._stakeholder_features(df, comments),
            "budget": self._budget_features(df)
        }

    # ==========================================================
    # Helper Functions
    # ==========================================================

    def _text(self, value):

        if pd.isna(value):
            return ""

        return str(value).strip().lower()

    def _is_completed(self, status):

        status = self._text(status)

        completed = [
            "completed",
            "complete",
            "done",
            "closed",
            "finished"
        ]

        return status in completed

    def _is_in_progress(self, status):

        status = self._text(status)

        progress = [
            "in progress",
            "progress",
            "active",
            "started"
        ]

        return status in progress

    def _is_not_started(self, status):

        status = self._text(status)

        pending = [
            "not started",
            "pending",
            "open"
        ]

        return status in pending

    def _is_yes(self, value):

        value = self._text(value)

        yes = [
            "yes",
            "y",
            "true",
            "1"
        ]

        return value in yes

    # ==========================================================
    # Schedule Features
    # ==========================================================

    def _schedule_features(self, df):

        total_tasks = len(df)

        completed_tasks = 0
        overdue_tasks = 0
        critical_overdue = 0

        today = pd.Timestamp.today().normalize()

        if "Status" in df.columns:
            completed_tasks = df["Status"].apply(
                self._is_completed
            ).sum()

        if "End Date" in df.columns:

            end_dates = pd.to_datetime(
                df["End Date"],
                errors="coerce"
            )

            overdue_mask = (
                (end_dates < today)
                &
                (~df["Status"].apply(self._is_completed))
            )

            overdue_tasks = overdue_mask.sum()

            if "Critical ?" in df.columns:

                critical_overdue = (
                    overdue_mask
                    &
                    df["Critical ?"].apply(self._is_yes)
                ).sum()

            next_week = today + pd.Timedelta(days=7)

            due_next_week = (
                (end_dates >= today)
                &
                (end_dates <= next_week)
            ).sum()

        else:

            due_next_week = 0

        average_variance = 0

        if "Variance" in df.columns:

            variance = pd.to_numeric(
                df["Variance"],
                errors="coerce"
            )

            average_variance = variance.mean()

            if pd.isna(average_variance):
                average_variance = 0

        return {

            "total_tasks": int(total_tasks),

            "completed_tasks": int(completed_tasks),

            "overdue_tasks": int(overdue_tasks),

            "critical_overdue_tasks": int(critical_overdue),

            "tasks_due_next_week": int(due_next_week),

            "average_variance": round(float(average_variance), 2)
        }

    # ==========================================================
    # Execution Features
    # ==========================================================

    def _execution_features(self, df):

        completed = 0
        in_progress = 0
        not_started = 0
        average_completion = 0

        if "Status" in df.columns:

            completed = df["Status"].apply(
                self._is_completed
            ).sum()

            in_progress = df["Status"].apply(
                self._is_in_progress
            ).sum()

            not_started = df["Status"].apply(
                self._is_not_started
            ).sum()

        if "% Complete" in df.columns:

            completion = pd.to_numeric(
                df["% Complete"],
                errors="coerce"
            )

            average_completion = completion.mean()

            if pd.isna(average_completion):
                average_completion = 0

        return {

            "completed_tasks": int(completed),

            "in_progress_tasks": int(in_progress),

            "not_started_tasks": int(not_started),

            "average_completion": round(float(average_completion), 2)
        }

    # ==========================================================
    # Milestone Features
    # ==========================================================

    def _milestone_features(self, df):

        if "Phase/Milestone" not in df.columns:

            return {
                "total_milestones": 0,
                "completed_milestones": 0,
                "overdue_milestones": 0,
                "critical_milestones": 0
            }

        milestone_df = df[
            df["Phase/Milestone"].notna()
        ]

        total = len(milestone_df)

        completed = milestone_df["Status"].apply(
            self._is_completed
        ).sum()

        overdue = 0

        today = pd.Timestamp.today().normalize()

        if "End Date" in milestone_df.columns:

            dates = pd.to_datetime(
                milestone_df["End Date"],
                errors="coerce"
            )

            overdue = (
                (dates < today)
                &
                (~milestone_df["Status"].apply(self._is_completed))
            ).sum()

        critical = 0

        if "Critical ?" in milestone_df.columns:

            critical = milestone_df[
                "Critical ?"
            ].apply(self._is_yes).sum()

        return {

            "total_milestones": int(total),

            "completed_milestones": int(completed),

            "overdue_milestones": int(overdue),

            "critical_milestones": int(critical)
        }

    # ==========================================================
    # Risk Features
    # ==========================================================

    def _risk_features(self, df):

        total_tasks = len(df)

        at_risk = 0
        critical = 0
        on_hold = 0
        dependency = 0

        if "At Risk?" in df.columns:

            at_risk = df[
                "At Risk?"
            ].apply(self._is_yes).sum()

        if "Critical ?" in df.columns:

            critical = df[
                "Critical ?"
            ].apply(self._is_yes).sum()

        if "On Hold?" in df.columns:

            on_hold = df[
                "On Hold?"
            ].apply(self._is_yes).sum()

        if "Predecessors" in df.columns:

            dependency = df[
                "Predecessors"
            ].notna().sum()

        risk_density = 0

        if total_tasks > 0:

            risk_density = at_risk / total_tasks

        return {

            "at_risk_tasks": int(at_risk),

            "critical_tasks": int(critical),

            "on_hold_tasks": int(on_hold),

            "dependency_count": int(dependency),

            "risk_density": round(risk_density, 3)
        }

    # ==========================================================
    # Stakeholder Features
    # ==========================================================

    def _stakeholder_features(self, df, comments):

        negative_words = [
            "delay",
            "blocked",
            "issue",
            "risk",
            "pending",
            "failed"
        ]

        positive_words = [
            "completed",
            "resolved",
            "approved",
            "done",
            "closed"
        ]

        negative = 0
        positive = 0

        if "Comments" in df.columns:

            for value in df["Comments"].fillna(""):

                text = self._text(value)

                if any(word in text for word in negative_words):
                    negative += 1

                if any(word in text for word in positive_words):
                    positive += 1

        comment_count = 0

        if comments is not None:
            comment_count = len(comments)

        missing_comments = 0

        if "Comments" in df.columns:
            missing_comments = df["Comments"].isna().sum()

        return {

            "comment_count": int(comment_count),

            "positive_comments": int(positive),

            "negative_comments": int(negative),

            "missing_comments": int(missing_comments)
        }

    # ==========================================================
    # Budget Features
    # ==========================================================

    def _budget_features(self, df):

        return {

            "available": False,

            "budget_health": None
        }