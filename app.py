"""
SmartHire AI – Multi-Agent Resume Analyzer
Main Streamlit Application Entrypoint
"""

import sys
from pathlib import Path
import streamlit as st

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ui.mock_data import DEFAULT_MOCK_HISTORY, DEFAULT_CURRENT_ANALYSIS
from ui.home import render_home_page
from ui.analyzer import render_analyzer_page
from ui.results import render_results_page
from ui.career import render_career_page
from ui.history import render_history_page
from utils.ollama_manager import check_ollama_connection, test_llm_prompt

# 1. Page Configuration
st.set_page_config(
    page_title="SmartHire AI – Multi-Agent Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 2. Session State Initialization
if "analysis_history" not in st.session_state:
    st.session_state["analysis_history"] = list(DEFAULT_MOCK_HISTORY)

if "current_analysis" not in st.session_state:
    st.session_state["current_analysis"] = dict(DEFAULT_CURRENT_ANALYSIS)

if "current_page" not in st.session_state:
    st.session_state["current_page"] = "Home Dashboard"

# 3. Sidebar Navigation Component
PAGES = {
    "Home Dashboard": "📊 Home Dashboard",
    "Resume Analyzer": "📄 Resume Analyzer",
    "Analysis Results": "📈 Analysis Results",
    "Career Recommendations": "🎯 Career Recommendations",
    "Analysis History": "📜 Analysis History",
}

with st.sidebar:
    st.markdown("## 📄 SmartHire AI")
    st.caption("Multi-Agent Recruitment & Resume Intelligence")
    st.markdown("---")

    # Map current_page to index
    page_keys = list(PAGES.keys())
    current_key = st.session_state["current_page"]
    selected_idx = page_keys.index(current_key) if current_key in page_keys else 0

    selected_page_key = st.radio(
        "Navigation",
        options=page_keys,
        format_func=lambda k: PAGES[k],
        index=selected_idx,
        key="nav_radio",
    )

    # Sync selection with session state
    if selected_page_key != st.session_state["current_page"]:
        st.session_state["current_page"] = selected_page_key
        st.rerun()

    st.markdown("---")
    
    # System & Engine Status Card (Phase 4: Real-time Ollama Verification)
    health = check_ollama_connection()
    with st.container(border=True):
        st.markdown("#### ⚙️ Local LLM Status")
        if health.is_online and health.is_model_available:
            st.success(f"🟢 **Ollama Connected**\nModel: `{health.configured_model}`")
        elif health.is_online and not health.is_model_available:
            st.warning(f"🟡 **Model Missing**\nModel `{health.configured_model}` not found.")
            st.caption(health.actionable_remedy)
        else:
            st.error("🔴 **Ollama Offline**")
            st.caption(health.actionable_remedy)

        # Interactive connection test button
        if st.button("🧪 Test LLM Response", use_container_width=True):
            with st.spinner("Testing local Ollama response..."):
                res = test_llm_prompt()
                if res.success:
                    st.success(f"✅ Responded in {res.latency_seconds}s:\n\n_{res.response_text}_")
                else:
                    st.error(f"❌ Test Failed: {res.error_message}")

    st.caption("SmartHire AI v1.0 • Built with Streamlit & CrewAI")

# 4. Page Routing Dispatcher
current_page = st.session_state["current_page"]

if current_page == "Home Dashboard":
    render_home_page()
elif current_page == "Resume Analyzer":
    render_analyzer_page()
elif current_page == "Analysis Results":
    render_results_page()
elif current_page == "Career Recommendations":
    render_career_page()
elif current_page == "Analysis History":
    render_history_page()
else:
    render_home_page()
