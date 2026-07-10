import streamlit as st
import plotly.graph_objects as go
import sys
import os


sys.path.append(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)


from main import run_project_health



# -------------------------------------------------
# Page Configuration
# -------------------------------------------------

st.set_page_config(
    page_title="Project Health Reporting Agent",
    layout="wide"
)


st.title("📊 Project Health Reporting Agent")


st.write(
    "AI-powered project health analysis using deterministic RAG scoring and LLM-based insights."
)



# -------------------------------------------------
# Session State
# -------------------------------------------------

if "health_result" not in st.session_state:
    st.session_state.health_result = None


if "ppt_path" not in st.session_state:
    st.session_state.ppt_path = None



# =================================================
# Generate Health Report
# =================================================

if st.button("🚀 Generate Health Report"):

    with st.spinner(
        "Analyzing project health..."
    ):

        result = run_project_health()

        st.session_state.health_result = result


    st.success(
        "Health report generated successfully!"
    )



# =================================================
# Display Results
# =================================================

if st.session_state.health_result:


    result = st.session_state.health_result


    projects = result["Projects"]



    # =================================================
    # Executive Dashboard
    # =================================================

    st.subheader(
        "📊 Portfolio Health Dashboard"
    )


    total_projects = len(projects)


    avg_score = sum(
        p["Health Score"]
        for p in projects
    ) / total_projects



    green_count = len(
        [
            p for p in projects
            if p["RAG Status"].lower() == "green"
        ]
    )


    amber_count = len(
        [
            p for p in projects
            if p["RAG Status"].lower() == "amber"
        ]
    )


    red_count = len(
        [
            p for p in projects
            if p["RAG Status"].lower() == "red"
        ]
    )



    col1, col2, col3, col4, col5 = st.columns(5)


    with col1:
        st.metric(
            "Total Projects",
            total_projects
        )


    with col2:
        st.metric(
            "Average Score",
            round(avg_score,2)
        )


    with col3:
        st.metric(
            "🟢 Green",
            green_count
        )


    with col4:
        st.metric(
            "🟠 Amber",
            amber_count
        )


    with col5:
        st.metric(
            "🔴 Red",
            red_count
        )



    st.markdown("---")



    # =================================================
    # Project Selector
    # =================================================


    st.subheader(
        "🔍 Project Analysis"
    )


    project_names = [
        p["Project"]
        for p in projects
    ]


    selected_project = st.selectbox(
        "Select Project",
        project_names
    )



    project = next(
        p for p in projects
        if p["Project"] == selected_project
    )



    # =================================================
    # Project Health Card
    # =================================================


    st.write(
        f"## 📂 {project['Project']}"
    )


    col1, col2 = st.columns(2)


    with col1:

        st.metric(
            "Health Score",
            project["Health Score"]
        )


    with col2:

        status = project["RAG Status"]


        if status.lower() == "green":

            st.success(
                "🟢 GREEN - Project Healthy"
            )


        elif status.lower() == "amber":

            st.warning(
                "🟠 AMBER - Management Attention Required"
            )


        else:

            st.error(
                "🔴 RED - Immediate Action Required"
            )



    # =================================================
    # Risk Breakdown
    # =================================================


    st.subheader(
        "⚠️ Risk Breakdown"
    )


    st.table(
        project["Risk Breakdown"]
    )
        # =================================================
    # Interactive Risk Bar Chart
    # =================================================

    st.subheader(
        "📊 Risk Dimension Analysis"
    )


    risk_data = project["Risk Breakdown"]


    fig = go.Figure()


    fig.add_trace(

        go.Bar(

            x=list(risk_data.values()),

            y=list(risk_data.keys()),

            orientation="h",

            text=[
                f"{score}%"
                for score in risk_data.values()
            ],

            textposition="auto",

            hovertemplate=
            "<b>%{y}</b><br>" +
            "Risk Score: %{x}%<extra></extra>"

        )

    )


    fig.update_layout(

        xaxis_title="Risk Score",

        yaxis_title="Health Dimension",

        xaxis=dict(
            range=[0,100]
        ),

        height=400,

        showlegend=False

    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # =================================================
    # AI Explanation
    # =================================================


    st.subheader(
        "🤖 AI Project Summary"
    )


    st.write(
        project["Reasoning"]
    )



    # =================================================
    # Portfolio Insights
    # =================================================


    st.subheader(
        "📈 Portfolio Executive Insights"
    )


    st.write(
        result["Portfolio Insights"]
    )



    # =================================================
    # PPT Generation
    # =================================================


    st.markdown("---")


    if st.button(
        "📂 Generate Executive PPT"
    ):


        with st.spinner(
            "Generating PowerPoint presentation..."
        ):


            st.session_state.ppt_path = result["PPT"]



        st.success(
            "Executive PPT generated successfully!"
        )



    # =================================================
    # PPT Download
    # =================================================


    if st.session_state.ppt_path:


        ppt_path = st.session_state.ppt_path


        if os.path.exists(ppt_path):


            with open(
                ppt_path,
                "rb"
            ) as file:


                ppt_bytes = file.read()



            st.download_button(

                label="📥 Download Executive PPT",

                data=ppt_bytes,

                file_name=os.path.basename(ppt_path),

                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"

            )


        else:

            st.error(
                "PPT file not found."
            )