"""
SmartHire AI – Analysis Results View (Phase 10)
Displays complete resume and job evaluation:
1. Match score & role alignment
2. Matching skills (Exact)
3. Missing skills (0%)
4. Partially demonstrated skills (50%)
5. Candidate profile overview
6. Target job requirements breakdown
7. Resume review (Strengths, Weaknesses, Improvements, Summary, Google XYZ project rewrites)
8. Career recommendations preview & navigation
9. Interview preparation questions preview & navigation
10. Downloadable Markdown report (.md)
11. Downloadable PDF report (.pdf)
12. Report timestamps & audit trail
13. Clean and professional dashboard layout with Pandas matrix
"""

from datetime import datetime
import streamlit as st
import pandas as pd

from utils.matching_engine import MATCHING_ENGINE_DISCLAIMER
from reports.report_generator import generate_markdown_report, generate_pdf_report


def render_results_page():
    analysis = st.session_state.get("current_analysis")

    if not analysis:
        st.title("📊 Analysis Results")
        st.warning("⚠️ No analysis data found. Please analyze a resume first in the **Resume Analyzer** tab.")
        if st.button("👉 Go to Resume Analyzer"):
            st.session_state["current_page"] = "Resume Analyzer"
            st.rerun()
        return

    # Header Card with Timestamp & Metadata (Item 12: Report Timestamps)
    st.title("📊 Candidate Analysis Dashboard")
    timestamp_display = analysis.get("analysis_date", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    meta_c1, meta_c2 = st.columns([3, 1.8])
    with meta_c1:
        st.markdown(f"**Candidate:** `{analysis.get('candidate_name', 'Applicant')}` | **File:** `{analysis.get('file_name', 'resume.pdf')}` ({analysis.get('file_size', 'N/A')})")
    with meta_c2:
        st.markdown(f"🕒 **Report Timestamp:** `{timestamp_display}`")
    st.caption(f"Report ID: `{analysis.get('id', 'RES-101')}` • Target Role: **{analysis.get('target_role', 'Target Role Evaluated')}**")

    # Transparent Non-ATS Disclaimer Callout
    disclaimer_text = analysis.get("disclaimer", MATCHING_ENGINE_DISCLAIMER)
    st.info(f"🛡️ **Non-ATS Evaluation Notice:** {disclaimer_text}")

    st.markdown("---")

    # =========================================================================
    # 1. Match Score Display Component (Item 1)
    # =========================================================================
    score = analysis.get("match_score", 0)
    grade = analysis.get("match_grade", "Candidate Assessment")
    mand_score = analysis.get("mandatory_score", score)
    pref_score = analysis.get("preferred_score", score)
    mand_weight = analysis.get("mandatory_weight", 0.70)
    pref_weight = analysis.get("preferred_weight", 0.30)
    formula_expl = analysis.get(
        "formula_explanation",
        f"Calculated using {int(mand_weight * 100)}% Mandatory weight and {int(pref_weight * 100)}% Preferred weight."
    )

    score_col1, score_col2, score_col3 = st.columns([1.5, 2, 1.5], gap="medium")

    with score_col1:
        st.container(border=True).metric(
            label="Overall Match Score",
            value=f"{score}%",
            delta=grade,
            delta_color="normal" if score >= 75 else "inverse",
        )

    with score_col2:
        with st.container(border=True):
            st.markdown(f"**Role Alignment:** `{grade}`")
            st.progress(min(max(score / 100.0, 0.0), 1.0))
            if score >= 80:
                st.caption("🟢 Strong alignment with must-have qualifications and technical expectations.")
            elif score >= 70:
                st.caption("🟡 Moderate alignment. Candidate meets core criteria with minor skill gaps.")
            else:
                st.caption("🔴 Significant skill gaps detected. Requires additional domain experience.")

    with score_col3:
        with st.container(border=True):
            st.markdown("**Weighted Criteria Breakdown:**")
            st.write(f"📌 **Mandatory ({int(mand_weight*100)}%):** `{mand_score:.1f}%`")
            st.write(f"⭐ **Preferred ({int(pref_weight*100)}%):** `{pref_score:.1f}%`")

    # Formula Explanation Card
    with st.expander("📐 Transparent Weighted Scoring Formula & Methodology", expanded=False):
        st.markdown(f"""
        **Formula:**
        `Final Score = ({mand_weight:.2f} × Mandatory Score [{mand_score:.1f}%]) + ({pref_weight:.2f} × Preferred Score [{pref_score:.1f}%])`

        **Scoring Rules:**
        - **Mandatory Requirements:** High priority ({int(mand_weight*100)}% weight)
        - **Preferred Requirements:** Secondary priority ({int(pref_weight*100)}% weight)
        - **Exact Matches:** Awarded **100% credit** (requires verifiable resume evidence)
        - **Partial Matches:** Awarded **50% credit** for foundational or adjacent tools
        - **Missing Skills:** Awarded **0% credit**

        *{formula_expl}*
        """)

    st.markdown("---")

    # =========================================================================
    # 5 & 6. Candidate Profile & Job Requirements Section (Items 5 & 6)
    # =========================================================================
    st.subheader("📑 Candidate Profile & Job Criteria Overview")
    profile_col, job_col = st.columns(2, gap="large")

    with profile_col:
        with st.container(border=True):
            st.markdown("#### 👤 5. Extracted Candidate Profile")
            profile = analysis.get("candidate_profile", {})
            st.write(f"**Candidate Name:** {analysis.get('candidate_name', 'Applicant')}")
            if profile.get("contact_info"):
                st.caption(f"📫 **Contact:** {profile.get('contact_info')}")

            st.markdown("**Education:**")
            for edu in profile.get("education", ["Extracted from resume"]):
                st.markdown(f"- 🎓 {edu}")

            st.markdown("**Work Experience:**")
            for exp in profile.get("work_experience", ["Demonstrated professional experience"]):
                st.markdown(f"- 💼 {exp}")

            st.markdown("**Extracted Technical Skills:**")
            t_skills = profile.get("technical_skills", analysis.get("matching_skills", []))
            st.write(" • ".join([f"`{s}`" for s in t_skills]))

            if profile.get("certifications"):
                st.markdown("**Certifications:**")
                for cert in profile.get("certifications", []):
                    st.markdown(f"- 📜 {cert}")

    with job_col:
        with st.container(border=True):
            st.markdown("#### 🎯 6. Target Job Requirements")
            job_reqs = analysis.get("job_requirements", {})
            st.write(f"**Target Role:** `{job_reqs.get('target_role', analysis.get('target_role', 'Target Role'))}`")
            st.caption(f"⏳ **Experience Expectation:** {job_reqs.get('experience_requirements', 'Standard domain experience')}")

            st.markdown("**Mandatory Required Skills (Must-Have):**")
            req_skills = job_reqs.get("required_skills", analysis.get("matching_skills", []))
            st.write(" • ".join([f"📌 `{s}`" for s in req_skills]))

            st.markdown("**Preferred Skills (Nice-to-Have):**")
            pref_skills = job_reqs.get("preferred_skills", analysis.get("missing_skills", []))
            st.write(" • ".join([f"⭐ `{s}`" for s in pref_skills]))

            st.markdown("**Core Responsibilities:**")
            for resp in job_reqs.get("core_responsibilities", ["System development and optimization"]):
                st.markdown(f"- {resp}")

    st.markdown("---")

    # =========================================================================
    # 2, 3, 4. Skills Breakdown Section (Items 2, 3, 4)
    # =========================================================================
    partial_matches = analysis.get("partial_matches", [])
    if partial_matches:
        skills_col1, skills_col2, skills_col3 = st.columns([1.2, 1.2, 1.2], gap="medium")
    else:
        skills_col1, skills_col2 = st.columns(2, gap="large")
        skills_col3 = None

    with skills_col1:
        st.subheader("✅ 2. Exact Matches (100%)")
        matching_skills = analysis.get("matching_skills", [])
        if matching_skills:
            for skill in matching_skills:
                st.markdown(f"- 🟢 **{skill}**")
        else:
            st.info("No exact matching skills found.")

    if skills_col3 is not None:
        with skills_col2:
            st.subheader("🔄 4. Partial Matches (50%)")
            for target_s, match_s in partial_matches:
                st.markdown(f"- 🟡 **{target_s}** *(via `{match_s}`)*")

        with skills_col3:
            st.subheader("⚠️ 3. Missing Skills (0%)")
            missing_skills = analysis.get("missing_skills", [])
            if missing_skills:
                for skill in missing_skills:
                    st.markdown(f"- 🟠 **{skill}**")
            else:
                st.success("No critical skill gaps identified!")
    else:
        with skills_col2:
            st.subheader("⚠️ 3. Missing Skills (0%)")
            missing_skills = analysis.get("missing_skills", [])
            if missing_skills:
                for skill in missing_skills:
                    st.markdown(f"- 🟠 **{skill}**")
            else:
                st.success("No critical skill gaps identified!")

    st.markdown("---")

    # =========================================================================
    # Comprehensive Skill Alignment Table (Pandas Engine)
    # =========================================================================
    st.subheader("📋 Comprehensive Skill Alignment Matrix (Pandas Engine)")
    st.caption("Line-by-line verification of job requirements against candidate resume evidence.")

    breakdown_df = analysis.get("breakdown_df")
    if isinstance(breakdown_df, pd.DataFrame) and not breakdown_df.empty:
        st.dataframe(
            breakdown_df,
            use_container_width=True,
            hide_index=True,
        )
    else:
        records = []
        for s in matching_skills:
            records.append({
                "Requirement": s,
                "Normalized": s.lower(),
                "Importance": "Mandatory",
                "Status": "Exact Match",
                "Awarded Credit": "100%",
                "Evidence Note": "Evidenced in candidate profile",
            })
        for s in missing_skills:
            records.append({
                "Requirement": s,
                "Normalized": s.lower(),
                "Importance": "Preferred" if "Cloud" in s or "AWS" in s else "Mandatory",
                "Status": "Missing",
                "Awarded Credit": "0%",
                "Evidence Note": "No explicit evidence found",
            })
        if records:
            st.dataframe(pd.DataFrame(records), use_container_width=True, hide_index=True)

    st.markdown("---")

    # =========================================================================
    # 7. Resume Review: Strengths & Weaknesses (Item 7)
    # =========================================================================
    st.subheader("🔍 7. Resume Review: Strengths & Weaknesses")
    st.caption("AI-grounded evaluation comparing verified candidate experience against target role standards.")

    diag_col1, diag_col2 = st.columns(2, gap="large")

    with diag_col1:
        with st.container(border=True):
            st.markdown("#### 💪 Verified Resume Strengths")
            st.caption("Standout achievements and verified competencies directly evidenced in the resume:")
            strengths = analysis.get("resume_strengths", [])
            for item in strengths:
                st.markdown(f"• 🟢 {item}")

    with diag_col2:
        with st.container(border=True):
            st.markdown("#### ⚠️ Diagnosed Resume Weaknesses")
            st.caption("Areas lacking quantifiable metrics, vague phrasing, or critical gaps:")
            weaknesses = analysis.get("resume_weaknesses", [])
            if weaknesses:
                for item in weaknesses:
                    st.markdown(f"• 🟠 {item}")
            else:
                st.info("No significant resume presentation weaknesses identified.")

    st.markdown("---")

    # Missing Keywords Analysis Section
    st.subheader("🔑 Missing Keyword Analysis (ATS Optimization)")
    st.caption("High-priority industry keywords, acronyms, and tools found in the job posting that do not appear in your resume:")

    missing_keywords = analysis.get("missing_keywords", [])
    if missing_keywords:
        kw_cols = st.columns(min(len(missing_keywords), 4))
        for idx, kw in enumerate(missing_keywords):
            col_target = kw_cols[idx % len(kw_cols)]
            with col_target:
                st.container(border=True).markdown(f"🏷️ **`{kw}`**")
        st.info("💡 **ATS Tip:** Adding these keywords naturally into your project descriptions and skills section will significantly improve recruiter search visibility.")
    else:
        st.success("🎉 Excellent! Your resume includes all primary high-impact keywords detected in the job description.")

    st.markdown("---")

    # Actionable Resume Enhancements Section
    st.subheader("✨ Actionable Resume Enhancements")
    st.caption("Targeted rewrites and recommendations grounded strictly in your genuine stated experience.")

    with st.container(border=True):
        st.markdown("#### 💡 Core Resume Improvement Recommendations")
        recommendations = analysis.get("improvement_recommendations", [])
        for item in recommendations:
            st.markdown(f"• {item}")

    summary_suggestions = analysis.get("professional_summary_suggestions", [])
    if summary_suggestions:
        with st.container(border=True):
            st.markdown("#### ✍️ Professional Summary / Elevator Pitch Suggestions")
            st.caption("Tailored 2-3 sentence summaries grounded in your verified technical background:")
            for idx, summ in enumerate(summary_suggestions, 1):
                st.markdown(f"**Option {idx}:**")
                st.info(f"_{summ}_")

    project_suggestions = analysis.get("project_description_suggestions", [])
    if project_suggestions:
        with st.container(border=True):
            st.markdown("#### 🚀 Project Description Enhancements (Google XYZ Formula)")
            st.caption("Upgrade bullet points to the **Accomplished [X] as measured by [Y], by doing [Z]** standard:")
            for p_item in project_suggestions:
                with st.expander(f"📁 {p_item.get('project_name', 'Featured Project')}", expanded=True):
                    orig_col, imp_col = st.columns(2)
                    with orig_col:
                        st.markdown("**Original / Standard Phrasing:**")
                        st.caption(f"_{p_item.get('original_bullet', '')}_")
                    with imp_col:
                        st.markdown("**✨ Enhanced Google XYZ Bullet:**")
                        st.success(f"{p_item.get('improved_bullet', '')}")
                    if p_item.get("formula_applied"):
                        st.caption(f"📐 **Formula Breakdown:** {p_item.get('formula_applied')}")

    st.markdown("---")

    # =========================================================================
    # 8 & 9. Career Recommendations & Interview Questions Preview (Items 8 & 9)
    # =========================================================================
    st.subheader("🎯 8 & 9. Career Growth & Interview Preparation Preview")
    career_preview_col1, career_preview_col2 = st.columns(2, gap="large")

    career_data = analysis.get("career_recommendations", {})
    with career_preview_col1:
        with st.container(border=True):
            st.markdown("#### 📚 8. Career Recommendations Snapshot")
            skills_to_learn = career_data.get("skills_to_learn", [])
            st.write(f"**Target Skills to Learn:** `{len(skills_to_learn)} items`")
            for s in skills_to_learn[:3]:
                st.markdown(f"- 🔹 **{s.get('skill', '')}** ({s.get('timeframe', '')})")
            projects = career_data.get("suggested_projects", [])
            st.write(f"**Skill-Gap Portfolio Projects:** `{len(projects)} suggested`")
            if st.button("👉 View Full Career Roadmap", use_container_width=True):
                st.session_state["current_page"] = "Career Recommendations"
                st.rerun()

    with career_preview_col2:
        with st.container(border=True):
            st.markdown("#### 🎙️ 9. Interview Questions Snapshot")
            tech_qs = career_data.get("technical_interview_questions", [])
            hr_qs = career_data.get("hr_interview_questions", [])
            st.write(f"**Technical Probing Questions:** `{len(tech_qs)} questions`")
            st.write(f"**HR & Behavioral Scenarios:** `{len(hr_qs)} scenarios`")
            st.caption("Includes detailed talking points and STAR methodology response guidelines.")
            if st.button("👉 View Full Interview Questions", use_container_width=True):
                st.session_state["current_page"] = "Career Recommendations"
                st.rerun()

    st.markdown("---")

    # =========================================================================
    # 10, 11, 12, 13. Downloadable Reports Section (Items 10, 11, 12, 13)
    # =========================================================================
    st.subheader("📥 10 & 11. Download Analysis Reports")
    st.caption(f"Generate decoupled, publication-grade reports in Markdown and PDF formats. Timestamped at: {timestamp_display}")

    down_card_col1, down_card_col2 = st.columns(2, gap="large")

    # 10. Generate Markdown Report
    with down_card_col1:
        with st.container(border=True):
            st.markdown("#### 📄 Markdown Report (.md)")
            st.caption("Clean GitHub-flavored markdown including all evaluations, matrix, and career roadmap.")
            md_content = generate_markdown_report(analysis)
            st.download_button(
                label="📥 Download Markdown Report (.md)",
                data=md_content,
                file_name=f"SmartHire_Analysis_{analysis.get('id', 'RES-101')}.md",
                mime="text/markdown",
                use_container_width=True,
                key="btn_download_md",
            )

    # 11. Generate PDF Report
    with down_card_col2:
        with st.container(border=True):
            st.markdown("#### 📑 PDF Executive Report (.pdf)")
            st.caption("Multi-page, professionally styled document with colored headings, tables, and audit timestamps.")
            try:
                pdf_bytes = generate_pdf_report(analysis)
                st.download_button(
                    label="📥 Download PDF Executive Report (.pdf)",
                    data=pdf_bytes,
                    file_name=f"SmartHire_Analysis_{analysis.get('id', 'RES-101')}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    key="btn_download_pdf",
                )
            except Exception as e:
                st.error(f"Error generating PDF report: {e}")
