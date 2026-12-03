"""
Resume Analyzer View
Provides interactive upload, document text extraction preview, job description input,
file metadata display, and validation.
"""

import streamlit as st
import time
from utils.resume_extractor import extract_resume_document
from ui.mock_data import create_mock_analysis_from_input
from utils.ollama_manager import check_ollama_connection
from crew.resume_crew import run_resume_crew

SAMPLE_JOB_DESCRIPTION = """Role: Senior AI & Agentic Systems Engineer
Company: CloudScale AI Solutions

Responsibilities:
- Architect, build, and deploy production multi-agent systems using CrewAI, LangChain, and Python.
- Integrate open-source local LLMs (e.g. Llama 3.2, Mistral) via Ollama and vLLM.
- Implement robust RAG pipelines with vector databases and structured semantic extraction.
- Establish automated evaluation benchmarks, guardrails, and telemetry for agent workflows.

Requirements:
- 3+ years of experience in Python, PyTorch/TensorFlow, and Machine Learning.
- Proven hands-on experience orchestrating agentic workflows and LLM reasoning loops.
- Familiarity with MLOps practices, Docker containerization, and experiment tracking.
- Strong analytical and problem-solving skills with a degree in Computer Science or related field."""


def render_analyzer_page():
    st.title("📄 Resume Analyzer")
    st.markdown(
        "Upload a candidate's resume and paste the target job description to evaluate role alignment, "
        "identify technical skill gaps, and receive tailored interview questions."
    )

    st.markdown("---")

    # Layout with 2 Columns: Resume Upload & Job Description
    col1, col2 = st.columns([1, 1], gap="large")

    extraction_result = None

    with col1:
        st.subheader("1. Candidate Resume")
        uploaded_file = st.file_uploader(
            "Upload Resume (PDF or DOCX)",
            type=["pdf", "docx"],
            help="Supported formats: Text-based PDF and Microsoft Word (.docx) files (max 10MB).",
        )

        candidate_name = st.text_input(
            "Candidate Name (Optional)",
            value="",
            placeholder="e.g. Sravya N.",
            help="Optional label for the candidate in the history report.",
        )

        # File Metadata & Text Extraction Preview (Phase 3 Integration)
        if uploaded_file is not None:
            # Execute local document extraction
            extraction_result = extract_resume_document(uploaded_file)
            size_display = extraction_result.formatted_file_size
            file_extension = extraction_result.file_type.upper()

            with st.container(border=True):
                st.markdown("#### 📑 Upload Details & Status")
                meta_col1, meta_col2 = st.columns(2)
                with meta_col1:
                    st.write(f"**File Name:** `{extraction_result.file_name}`")
                    st.write(f"**Format:** {file_extension} Document")
                with meta_col2:
                    st.write(f"**File Size:** `{size_display}`")
                    if extraction_result.is_success:
                        st.write("**Extraction:** 🟢 `Ready`")
                    elif extraction_result.is_scanned:
                        st.write("**Extraction:** ⚠️ `Scanned / Image`")
                    else:
                        st.write("**Extraction:** 🔴 `Failed`")

            # Handle extraction states
            if not extraction_result.is_success:
                if extraction_result.is_scanned:
                    st.warning(f"⚠️ {extraction_result.error_message}")
                else:
                    st.error(f"❌ {extraction_result.error_message}")
            else:
                st.success(f"✅ Extracted **{extraction_result.word_count}** words across {extraction_result.page_count} section(s).")
                
                # Extracted text preview section
                with st.expander("👁️ Extracted Resume Text Preview", expanded=False):
                    st.caption(
                        f"📊 Statistics: {extraction_result.word_count} words | "
                        f"{extraction_result.character_count} characters"
                    )
                    st.text_area(
                        "Extracted Text",
                        value=extraction_result.text,
                        height=200,
                        disabled=True,
                        label_visibility="collapsed",
                    )
        else:
            st.info("ℹ️ Please select a `.pdf` or `.docx` resume to begin.")

    with col2:
        st.subheader("2. Target Job Description")
        
        # Helper button to load sample JD for quick testing
        c1, c2 = st.columns([3, 1])
        with c2:
            if st.button("📋 Load Sample JD", use_container_width=True):
                st.session_state["jd_input_text"] = SAMPLE_JOB_DESCRIPTION

        jd_text = st.text_area(
            "Paste Job Description Here",
            value=st.session_state.get("jd_input_text", ""),
            height=260,
            placeholder="Paste the full job posting requirements, responsibilities, and qualifications...",
            key="jd_text_area",
        )

    st.markdown("---")

    # Evaluation Mode Selector
    health = check_ollama_connection()
    ollama_ready = health.is_online and health.is_model_available

    col_mode1, col_mode2 = st.columns([2, 1])
    with col_mode1:
        if ollama_ready:
            eval_mode = st.radio(
                "Evaluation Engine:",
                options=["🤖 Full Multi-Agent Evaluation (CrewAI + Ollama)", "⚡ Fast Engine (Deterministic Matching)"],
                index=0,
                horizontal=True,
                help="Multi-Agent mode executes all 5 agents sequentially using your local Ollama Llama 3.2 model. Fast mode provides deterministic matching in seconds.",
            )
        else:
            st.caption(f"ℹ️ Local LLM Status: {health.actionable_remedy}. Using Fast Deterministic Matching Engine.")
            eval_mode = "⚡ Fast Engine (Deterministic Matching)"

    # Analyze Button & Validation
    btn_col1, btn_col2, btn_col3 = st.columns([1, 2, 1])
    with btn_col2:
        analyze_clicked = st.button("🚀 Analyze Resume", type="primary", use_container_width=True)

    if analyze_clicked:
        # Input Validation
        if uploaded_file is None:
            st.error("❌ Validation Error: Please upload a resume file (PDF or DOCX) before proceeding.")
        elif extraction_result is not None and not extraction_result.is_success:
            st.error(f"❌ Validation Error: Cannot analyze document. {extraction_result.error_message}")
        elif not jd_text.strip():
            st.error("❌ Validation Error: Please provide a job description.")
        elif len(jd_text.strip()) < 30:
            st.warning("⚠️ Warning: The provided job description is very brief. Paste the complete job requirements for accurate matching.")
        else:
            detected_name = candidate_name.strip() if candidate_name.strip() else uploaded_file.name.split(".")[0].replace("_", " ").title()
            resume_content = extraction_result.text if extraction_result and extraction_result.is_success else ""

            if "Full Multi-Agent" in eval_mode:
                with st.status("🤖 Running SmartHire AI 5-Agent Multi-Agent Workflow (Local Ollama)...", expanded=True) as status:
                    st.write("1️⃣ Resume Parser: Extracting candidate profile & verified facts...")
                    st.write("2️⃣ Job Description Analyst: Identifying mandatory vs. preferred requirements...")
                    st.write("3️⃣ Skill Matching Specialist: Evaluating exact/partial alignment & missing keywords...")
                    st.write("4️⃣ Resume Reviewer: Diagnosing strengths & weaknesses, applying Google XYZ formula...")
                    st.write("5️⃣ Career Advisor: Constructing personalized learning roadmap & interview questions...")

                    crew_res = run_resume_crew(
                        resume_text=resume_content,
                        job_description=jd_text,
                        verbose=False,
                    )

                    if crew_res.success and crew_res.structured_data:
                        analysis_result = crew_res.structured_data
                        status.update(label=f"✅ Multi-Agent Workflow Complete in {crew_res.execution_time_seconds}s!", state="complete", expanded=False)
                    else:
                        st.warning("⚠️ Local multi-agent run encountered an error. Falling back to deterministic matching engine.")
                        analysis_result = create_mock_analysis_from_input(
                            candidate_name=detected_name,
                            file_name=uploaded_file.name,
                            file_size_bytes=len(uploaded_file.getvalue()),
                            job_description=jd_text,
                            resume_text=resume_content,
                        )
                        status.update(label="✅ Analysis Complete!", state="complete", expanded=False)
            else:
                with st.status("⚡ Running Deterministic Matching Engine & Analysis Synthesizer...", expanded=True) as status:
                    st.write("1️⃣ Ingesting and normalizing extracted technical skills...")
                    time.sleep(0.4)
                    st.write("2️⃣ Categorizing mandatory vs preferred criteria...")
                    time.sleep(0.4)
                    st.write("3️⃣ Evaluating exact matches, partial credits, and missing keywords...")
                    time.sleep(0.4)
                    st.write("4️⃣ Synthesizing career roadmap, project blueprints, and interview prep...")
                    time.sleep(0.4)
                    status.update(label="✅ Analysis Complete!", state="complete", expanded=False)

                analysis_result = create_mock_analysis_from_input(
                    candidate_name=detected_name,
                    file_name=uploaded_file.name,
                    file_size_bytes=len(uploaded_file.getvalue()),
                    job_description=jd_text,
                    resume_text=resume_content,
                )

            # Update session state
            st.session_state["current_analysis"] = analysis_result
            
            # Prepend to history
            history = st.session_state.get("analysis_history", [])
            new_history_entry = {
                "id": analysis_result["id"],
                "candidate_name": analysis_result["candidate_name"],
                "file_name": analysis_result["file_name"],
                "file_size": analysis_result["file_size"],
                "target_role": "Target Role Evaluated",
                "match_score": analysis_result["match_score"],
                "status": "Completed",
                "date": analysis_result["analysis_date"],
            }
            st.session_state["analysis_history"] = [new_history_entry] + history

            st.success(f"🎉 Analysis for **{detected_name}** completed! Overall Match Score: **{analysis_result['match_score']}%** ({analysis_result['match_grade']})")

            # Quick Navigation CTA
            nav_col1, nav_col2 = st.columns(2)
            with nav_col1:
                if st.button("📊 View Analysis Results", use_container_width=True):
                    st.session_state["current_page"] = "Analysis Results"
                    st.rerun()
            with nav_col2:
                if st.button("🎯 View Career Recommendations", use_container_width=True):
                    st.session_state["current_page"] = "Career Recommendations"
                    st.rerun()
