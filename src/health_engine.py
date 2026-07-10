import pandas as pd


class ProjectHealthEngine:

    def __init__(self):

        self.weights = {
            "Schedule": 0.30,
            "Milestone": 0.20,
            "Execution": 0.15,
            "Risk & Blockers": 0.15,
            "Stakeholder": 0.10,
            "Budget": 0.10
        }


    # -------------------------
    # Schedule Health
    # -------------------------

    def calculate_schedule_risk(self, schedule):

     total = schedule["total_tasks"]

     if total == 0:
        return 30

     overdue_percent = (
        schedule["overdue_tasks"] / total
    ) * 100

     if overdue_percent < 10:
        return 20
     elif overdue_percent <= 25:
        return 50
     else:
        return 80



    # -------------------------
    # Milestone Health
    # -------------------------

    def calculate_milestone_risk(self, milestone):

        total = milestone["total_milestones"]

        if total == 0:
            return 30

        completion = (
            milestone["completed_milestones"] / total
        )

        if completion > 0.80:
            return 0
        elif completion > 0.50:
            return 50
        else:
            return 80


    # -------------------------
    # Execution Health
    # -------------------------

    def calculate_execution_risk(self, execution):

        avg = execution["average_completion"]

        if avg <= 1:
            avg *= 100

        if avg > 80:
            return 0
        elif avg >= 50:
            return 40
        else:
            return 70
#Handle Decimal percentage values
        if avg_completion <= 1:
            avg_completion = avg_completion * 100

        if avg_completion > 80:
            return 0

        elif avg_completion >= 50:
            return 40

        else:
            return 70



    # -------------------------
    # Risk & Blockers
    # -------------------------
    def calculate_blocker_risk(self, risk):

     total = (
        risk["at_risk_tasks"] +
        risk["on_hold_tasks"]
    )

     if total == 0:
        return 0
     elif total < 5:
        return 50
     else:
        return 80



    # -------------------------
    # Stakeholder Health
    # -------------------------
    def calculate_stakeholder_risk(self, stakeholder):

        if stakeholder["comment_count"] == 0:
            return 30

        negative = stakeholder["negative_comments"]

        if negative == 0:
            return 0
        elif negative < 3:
            return 50
        else:
            return 80
        
    # -------------------------
    # Budget Health
    # -------------------------

    def calculate_budget_risk(self, budget):

        if not budget["available"]:
            return 30

        return budget["budget_health"]
    
    # -------------------------
    # RAG Mapping
    # -------------------------

    def determine_rag(self, score, risk_breakdown):


        # Critical risk override
        if (
            risk_breakdown["Execution"] >= 70
            or
            risk_breakdown["Schedule"] >= 80
            or
            risk_breakdown["Risk & Blockers"] >= 80
        ):
            return "Amber"


        if score <= 30:
            return "Green"

        elif score <= 60:
            return "Amber"

        else:
            return "Red"



    # -------------------------
    # Main Analysis
    # -------------------------

    def analyze_project(
            self,
            features,
            project_name
    ):


        schedule = self.calculate_schedule_risk(
            features["schedule"]
        )

        milestone = self.calculate_milestone_risk(features["milestone"])

        execution = self.calculate_execution_risk(features["execution"])

        blockers = self.calculate_blocker_risk(features["risk"])

        stakeholder = self.calculate_stakeholder_risk(features["stakeholder"])

        budget = self.calculate_budget_risk(features["budget"])



        health_score = (

            schedule * self.weights["Schedule"]

            +

            milestone * self.weights["Milestone"]

            +

            execution * self.weights["Execution"]

            +

            blockers * self.weights["Risk & Blockers"]

            +

            stakeholder * self.weights["Stakeholder"]

            +

            budget * self.weights["Budget"]

        )


        risk_breakdown = {

            "Schedule": schedule,

            "Execution": execution,

            "Risk & Blockers": blockers

        }


        return {

            "Project": project_name,

            "Health Score": round(
                health_score,
                2
            ),

            "RAG Status":
                self.determine_rag(
                    health_score,
                    risk_breakdown
                ),

            "Risk Breakdown": {

                "Schedule": schedule,

                "Milestone": milestone,

                "Execution": execution,

                "Risk & Blockers": blockers,

                "Stakeholder": stakeholder,

                "Budget": budget

            }

        }