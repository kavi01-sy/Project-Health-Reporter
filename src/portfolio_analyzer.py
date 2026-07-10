from collections import Counter


class PortfolioAnalyzer:
    """
    Builds a portfolio-level summary from multiple project analyses.

    Each project contains:
        - Health Report
        - Engineered Features
        - AI Reasoning

    This class is intentionally independent of Excel files.
    """

    def analyze(self, portfolio_data):

        if not portfolio_data:

            return {

                "Portfolio Summary": {},

                "Projects": []

            }

        green = 0
        amber = 0
        red = 0

        total_score = 0

        highest_score = -1
        highest_project = None

        risk_counter = Counter()

        project_summaries = []

        missing_budget = 0
        missing_comments = 0

        # -----------------------------------------
        # Process every project
        # -----------------------------------------

        for project in portfolio_data:

            report = project.get("Health Report", {})

            features = project.get("Features", {})

            reasoning = project.get("AI Reasoning", "")

            project_name = report.get(
                "Project",
                "Unknown Project"
            )

            score = report.get(
                "Health Score",
                0
            )

            rag = report.get(
                "RAG Status",
                "Unknown"
            )

            risk_breakdown = report.get(
                "Risk Breakdown",
                {}
            )

            total_score += score

            # -----------------------
            # Count RAG
            # -----------------------

            if rag == "Green":
                green += 1

            elif rag == "Amber":
                amber += 1

            elif rag == "Red":
                red += 1

            # -----------------------
            # Highest Risk Project
            # -----------------------

            if score > highest_score:

                highest_score = score

                highest_project = {

                    "Project": project_name,

                    "Health Score": score,

                    "RAG Status": rag,

                    "Reasoning": reasoning

                }

            # -----------------------
            # Emerging Risks
            # -----------------------

            for category, value in risk_breakdown.items():

                if value >= 50:

                    risk_counter[category] += 1

            # -----------------------
            # Data Quality
            # -----------------------

            if risk_breakdown.get("Budget", 0) == 30:

                missing_budget += 1

            if risk_breakdown.get("Stakeholder", 0) == 30:

                missing_comments += 1

            # -----------------------
            # Store Project Snapshot
            # -----------------------

            project_summaries.append({

                "Project": project_name,

                "Health Score": score,

                "RAG Status": rag,

                "Risk Breakdown": risk_breakdown,

                "Features": features,

                "AI Reasoning": reasoning

            })

        # -----------------------------------------
        # Portfolio Metrics
        # -----------------------------------------

        total_projects = len(portfolio_data)

        average_score = round(
            total_score / total_projects,
            2
        )

        if average_score <= 30:

            portfolio_status = "Green"

        elif average_score <= 60:

            portfolio_status = "Amber"

        else:

            portfolio_status = "Red"

        # -----------------------------------------
        # Common Risks
        # -----------------------------------------

        common_risks = [

            risk

            for risk, count in risk_counter.items()

            if count >= 2

        ]

        # -----------------------------------------
        # Data Quality
        # -----------------------------------------

        data_quality = []

        if missing_budget:

            data_quality.append(
                f"Budget information unavailable in {missing_budget} project(s)."
            )

        if missing_comments:

            data_quality.append(
                f"Stakeholder comments missing in {missing_comments} project(s)."
            )

        if not data_quality:

            data_quality.append(
                "Project data quality is good."
            )

        # -----------------------------------------
        # Return Portfolio Repository
        # -----------------------------------------

        return {

            "Portfolio Summary": {

                "Total Projects": total_projects,

                "Green Projects": green,

                "Amber Projects": amber,

                "Red Projects": red,

                "Average Health Score": average_score,

                "Portfolio Status": portfolio_status,

                "Common Risks": common_risks,

                "Highest Risk Project": highest_project,

                "Data Quality": data_quality

            },

            "Projects": project_summaries

        }