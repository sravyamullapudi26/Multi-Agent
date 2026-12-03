"""
Analysis History View
Maintains and displays past analysis reports, scores, timestamps, and status.
"""

import streamlit as st
import pandas as pd


def render_history_page():
    st.title("📜 Analysis History")
    st.markdown("Browse, inspect, and reload previously evaluated candidate reports.")

    st.markdown("---")

    history = st.session_state.get("analysis_history", [])

    if not history:
        st.info("No analysis history available yet. Upload and analyze a resume to see entries here.")
        if st.button("👉 Go to Resume Analyzer"):
            st.session_state["current_page"] = "Resume Analyzer"
            st.rerun()
        return

    # Filter / Search controls
    filter_col1, filter_col2 = st.columns([2, 1])
    with filter_col1:
        search_query = st.text_input("🔍 Search by Candidate or File Name", placeholder="e.g. Sravya or resume.pdf")
    with filter_col2:
        status_filter = st.selectbox("Filter by Status", ["All", "Completed", "Reviewed", "Action Needed"])

    # Apply filters
    filtered_history = history
    if search_query.strip():
        q = search_query.lower()
        filtered_history = [
            item for item in filtered_history
            if q in item["candidate_name"].lower() or q in item["file_name"].lower()
        ]
    if status_filter != "All":
        filtered_history = [item for item in filtered_history if item["status"] == status_filter]

    st.write(f"Showing **{len(filtered_history)}** of **{len(history)}** total records:")

    # Card list with quick actions
    for item in filtered_history:
        with st.container(border=True):
            col_info, col_score, col_status, col_btn = st.columns([3, 1.2, 1.5, 1.5], gap="small")
            
            with col_info:
                st.markdown(f"**{item['candidate_name']}** (`{item['id']}`)")
                st.caption(f"📁 {item['file_name']} ({item.get('file_size', 'N/A')}) • 🕒 {item['date']}")
                st.write(f"🎯 Role: *{item['target_role']}*")

            with col_score:
                score = item["match_score"]
                st.metric("Match Score", f"{score}%")

            with col_status:
                status = item["status"]
                if status == "Completed":
                    st.success(f"Status: {status}")
                elif status == "Reviewed":
                    st.info(f"Status: {status}")
                else:
                    st.warning(f"Status: {status}")

            with col_btn:
                st.write("")
                if st.button("🔎 View Report", key=f"btn_view_{item['id']}", use_container_width=True):
                    # In a full app, we look up the full analysis by ID
                    # If this matches current_analysis, load it, otherwise set candidate info
                    curr = st.session_state.get("current_analysis", {})
                    curr["candidate_name"] = item["candidate_name"]
                    curr["file_name"] = item["file_name"]
                    curr["match_score"] = item["match_score"]
                    curr["id"] = item["id"]
                    curr["analysis_date"] = item["date"]
                    st.session_state["current_analysis"] = curr
                    st.session_state["current_page"] = "Analysis Results"
                    st.rerun()

    st.markdown("---")
    
    # Export / Clear actions
    action_col1, action_col2 = st.columns([3, 1])
    with action_col2:
        if st.button("🗑️ Reset to Default Mock History", use_container_width=True):
            from ui.mock_data import DEFAULT_MOCK_HISTORY
            st.session_state["analysis_history"] = list(DEFAULT_MOCK_HISTORY)
            st.success("History reset to sample records.")
            st.rerun()
