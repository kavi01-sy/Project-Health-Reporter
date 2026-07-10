import os

from src.data_loader import DataLoader
from src.validator import ProjectValidator
from src.preprocessor import ProjectPreprocessor
from src.feature_engineering import FeatureEngineer
from src.health_engine import ProjectHealthEngine
from src.LLM import LLMReasoning
from src.portfolio_analyzer import PortfolioAnalyzer
from src.ppt_generator import PPTGenerator



def run_project_health(project_name):
    if project_name == "S2P Project":

        file_path = (
            "data/S2P Project.xlsx"
        )


    elif project_name == "Project Plan B":

        file_path = (
            "data/Project Plan B.xlsx"
        )


    else:

        raise ValueError(
            "Invalid project selected"
        )


    # ==========================================================
    # Initialize Components
    # ==========================================================

    loader = DataLoader("data")

    projects = loader.load_all_projects()


    validator = ProjectValidator()

    preprocessor = ProjectPreprocessor()

    feature_engineer = FeatureEngineer()

    health_engine = ProjectHealthEngine()

    portfolio_analyzer = PortfolioAnalyzer()

    llm = LLMReasoning()

    ppt = PPTGenerator()



    portfolio_data = []

    project_results = []



    # ==========================================================
    # Process Projects
    # ==========================================================

    for project in projects:


        # -------------------------
        # Validation
        # -------------------------

        validation_report = validator.validate(project)


        print(
            f"\nValidation completed : {validation_report['workbook']}"
        )



        # -------------------------
        # Preprocessing
        # -------------------------

        clean_project, preprocess_report = (
            preprocessor.preprocess(project)
        )


        print(
            "Preprocessing completed"
        )



        # -------------------------
        # Feature Engineering
        # -------------------------

        features = feature_engineer.generate_features(
            clean_project
        )



        # -------------------------
        # Health Engine
        # -------------------------

        project_name = project.get(
            "workbook_name",
            "Unknown Project"
        )


        health_report = health_engine.analyze_project(
            features,
            project_name
        )


        print(
            f"{project_name} --> {health_report['RAG Status']}"
        )



        # -------------------------
        # LLM Reasoning
        # -------------------------

        reasoning = llm.generate_reasoning(

            project_name=project_name,

            health_report=health_report,

            features=features

        )



        # -------------------------
        # Store Project Results
        # -------------------------

        project_results.append({

            "Project": project_name,

            "Health Score":
                health_report["Health Score"],

            "RAG Status":
                health_report["RAG Status"],

            "Risk Breakdown":
                health_report["Risk Breakdown"],

            "Reasoning":
                reasoning

        })



        # -------------------------
        # Portfolio Data
        # -------------------------

        portfolio_data.append({

            "Project":
                project_name,

            "Health Report":
                health_report,

            "Features":
                features,

            "AI Reasoning":
                reasoning

        })



    # ==========================================================
    # Portfolio Analysis
    # ==========================================================

    portfolio_summary = portfolio_analyzer.analyze(
        portfolio_data
    )


    portfolio_story = llm.generate_portfolio_insights(

        portfolio_summary,

        portfolio_data

    )


    summary = portfolio_summary["Portfolio Summary"]



    print("\nPortfolio Analysis Completed")



    # ==========================================================
    # Generate PPT
    # ==========================================================


    output_folder = "output"


    os.makedirs(
        output_folder,
        exist_ok=True
    )


    output_file = os.path.abspath(

        os.path.join(

            output_folder,

            "Project_Health_Report.pptx"

        )

    )



    ppt.generate(

        summary=summary,

        portfolio_data=portfolio_data,

        portfolio_story=portfolio_story,

        project_summary=project_results,

        portfolio_summary=summary,

        output_file=output_file

    )



    # Verify PPT creation

    if not os.path.exists(output_file):

        raise FileNotFoundError(
            "PPT generation failed. File was not created."
        )



    print(
        f"\nPPT Created Successfully: {output_file}"
    )



    # ==========================================================
    # Return Data To Streamlit
    # ==========================================================

    return {


        "Projects":

            project_results,


        "Portfolio Insights":

            portfolio_story,


        "Portfolio Summary":

            summary,


        "PPT":

            output_file

    }




# ==========================================================
# Run From Terminal
# ==========================================================

if __name__ == "__main__":


    result = run_project_health()


    print("\nFINAL RESULT")

    print(result)