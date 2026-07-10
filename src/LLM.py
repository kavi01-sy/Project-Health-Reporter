import os
from dotenv import load_dotenv

try:
    from google import genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


class LLMReasoning:

    def __init__(self):

        load_dotenv()

        api_key = os.getenv("GEMINI_API_KEY")

        self.client = None

        if GEMINI_AVAILABLE and api_key:
            self.client = genai.Client(api_key=api_key)


    def generate_reasoning(
        self,
        project_name,
        health_report,
        features
    ):

        prompt = f"""
You are a Senior Project Management Officer (PMO) preparing an executive project health summary.

A deterministic Project Health Engine has already calculated the Health Score and RAG Status.

IMPORTANT:
- Never change Health Score.
- Never change RAG Status.
- Do not calculate new metrics.
- Use only provided information.

Project Name:
{project_name}

Health Score:
{health_report["Health Score"]}

RAG Status:
{health_report["RAG Status"]}

Risk Breakdown:
{health_report["Risk Breakdown"]}

Project Features:
{features}

Generate:

PROJECT SUMMARY
Exactly 2 concise sentences.

KEY STRENGTHS
Maximum 3 bullets.

KEY RISKS
Maximum 3 bullets.

RECOMMENDED ACTIONS
Maximum 3 bullets.

DATA QUALITY
One sentence.

Keep response under 120 words.
"""

        # Try Gemini first
        if self.client:

            try:
                response = self.client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents=prompt
                )

                return response.text

            except Exception as e:
                print(
                    "Gemini unavailable. Using fallback reasoning."
                )


        # Fallback response
        return f"""
PROJECT SUMMARY

{project_name} received its health status based on deterministic evaluation of schedule, execution progress, milestone tracking, and risk indicators.

The project requires monitoring of key delivery areas to maintain successful execution.

KEY STRENGTHS
• Structured project health evaluation
• Progress tracking available
• Data-driven assessment

KEY RISKS
• Schedule performance requires attention
• Execution progress needs monitoring
• Missing project information

RECOMMENDED ACTIONS
• Review delayed activities
• Track critical milestones
• Update missing project data

DATA QUALITY
Some project information is incomplete and should be updated.
"""


    def generate_portfolio_insights(
        self,
        portfolio_summary,
        portfolio_data
    ):

        prompt = f"""
You are a Vice President of Professional Services preparing a monthly portfolio review.

Portfolio Summary:
{portfolio_summary}

Project Details:
{portfolio_data}

Generate:

EXECUTIVE SUMMARY
2 sentences.

PORTFOLIO TRENDS
3 bullets.

EMERGING RISKS
3 bullets.

BUSINESS IMPACT
2 sentences.

LEADERSHIP RECOMMENDATIONS
3 bullets.

Maximum 220 words.
"""

        if self.client:

            try:
                response = self.client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents=prompt
                )

                return response.text

            except Exception:
                print(
                    "Gemini unavailable. Using fallback portfolio insights."
                )


        return """
EXECUTIVE SUMMARY

Portfolio analysis indicates projects require continuous monitoring based on schedule, execution, and risk indicators.

PORTFOLIO TRENDS

• Delivery timelines require tracking
• Project execution varies across initiatives
• Data completeness impacts visibility

EMERGING RISKS

• Potential schedule delays
• Resource alignment challenges
• Limited risk visibility

BUSINESS IMPACT

Proactive monitoring will improve delivery confidence and stakeholder visibility.

LEADERSHIP RECOMMENDATIONS

• Review high-risk projects weekly
• Assign owners for mitigation actions
• Improve project data quality
"""