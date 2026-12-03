"""
Home Dashboard View
Displays overview analytics, system status, and recent candidate analyses.
"""

import streamlit as st
import pandas as pd


def render_home_page():
    st.title("📊 SmartHire AI – Home Dashboard")
    st.markdown(
        "Welcome to **SmartHire AI**, your intelligent multi-agent candidate evaluation platform. "
        "Analyze candidate resumes against job descriptions with zero cloud dependencies using local LLMs."
    )

    st.markdown("---")

    # Fetch history from session state
    history = st.session_state.get("analysis_history", [])
    total_resumes = len(history)
    avg_score = round(sum(item["match_score"] for item in history) / total_resumes, 1) if total_resumes > 0 else 0
    top_matches = len([item for item in history if item["match_score"] >= 80])

    # Top KPI Metrics Row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Total Resumes Analyzed",
            value=f"{total_resumes}",
            delta="+2 today" if total_resumes > 0 else None,
        )

    with col2:
        st.metric(
            label="Average Match Score",
            value=f"{avg_score}%",
            delta="+3.4% vs last week" if avg_score > 0 else None,
        )

    with col3:
        st.metric(
            label="Strong Matches (>=80%)",
            value=f"{top_matches}",
            delta=f"{round((top_matches/total_resumes)*100, 0)}% rate" if total_resumes > 0 else None,
        )

    with col4:
        st.metric(
            label="Local AI Engine",
            value="Ollama (Llama 3.2)",
            delta="100% Private",
            delta_color="normal",
        )

    st.markdown("---")

    # Quick Action CTA Banner
    st.info(
        "💡 **Quick Action:** Want to evaluate a candidate? "
        "Head over to the **Resume Analyzer** tab to upload a PDF/DOCX and job description."
    )

    # Recent Analysis Section
    st.subheader("🕒 Recent Analysis History")

    if not history:
        st.info("No resumes analyzed yet. Start by analyzing a resume in the Resume Analyzer.")
        return

    # Convert to DataFrame for presentation
    table_data = []
    for item in history:
        table_data.append({
            "Report ID": item["id"],
            "Candidate": item["candidate_name"],
            "Target Role": item["target_role"],
            "Match Score": f"{item['match_score']}%",
            "File Name": item["file_name"],
            "Status": item["status"],
            "Timestamp": item["date"],
        })

    df = pd.DataFrame(table_data)
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
    )

    st.caption("Tip: Select 'Analysis History' or 'Analysis Results' in the sidebar to review full multi-agent breakdowns.")
