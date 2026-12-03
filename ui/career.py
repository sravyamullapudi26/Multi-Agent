"""
Career Recommendations View
Provides structured upskilling roadmap, suggested projects based on skill gaps,
and comprehensive technical & HR interview preparation guides.
"""

import streamlit as st


def render_career_page():
    analysis = st.session_state.get("current_analysis")

    if not analysis:
        st.title("🎯 Career Recommendations")
        st.warning("⚠️ No candidate analysis found. Please run an analysis in the **Resume Analyzer** first.")
        if st.button("👉 Go to Resume Analyzer"):
            st.session_state["current_page"] = "Resume Analyzer"
            st.rerun()
        return

    career_data = analysis.get("career_recommendations", {})
    candidate_name = analysis.get("candidate_name", "Candidate")
    target_role = analysis.get("target_role", "Target Role")
    verdict = career_data.get("final_hiring_recommendation", "Strong Candidate")

    st.title("🎯 AI Career Advisory & Interview Roadmap")
    st.markdown(
        f"Personalized career acceleration strategy, skill-gap project blueprints, "
        f"and interview preparation for **{candidate_name}** targeting **{target_role}**."
    )

    # Clear distinction notice
    st.info(
        "💡 **Career Guidance Notice:** The recommendations, learning roadmaps, and interview "
        "questions below represent forward-looking guidance to help you bridge qualification gaps. "
        "They are strictly separated from your verified factual credentials."
    )

    st.markdown("---")

    # Executive Verdict Banner
    verdict_col1, verdict_col2 = st.columns([1.5, 3])
    with verdict_col1:
        with st.container(border=True):
            st.markdown("#### 🏆 Hiring Verdict")
            if "strong" in verdict.lower():
                st.success(f"**{verdict}**")
            elif "potential" in verdict.lower():
                st.warning(f"**{verdict}**")
            else:
                st.error(f"**{verdict}**")
    with verdict_col2:
        with st.container(border=True):
            st.markdown("#### 🎯 Strategic Summary")
            st.caption(
                f"Candidate exhibits a **{analysis.get('match_score', 80)}%** competency alignment. "
                f"Addressing the top skill gaps through the targeted projects below will position "
                f"the candidate as a top-tier contender for {target_role} positions."
            )

    st.markdown("---")

    # Section 10: Personalized Learning Roadmap (Item 10)
    st.subheader("📚 10. Personalized Learning Roadmap")
    st.caption("Prioritized step-by-step upskilling schedule addressing critical missing competencies:")

    skills_to_learn = career_data.get("skills_to_learn", [])
    if skills_to_learn:
        for idx, item in enumerate(skills_to_learn, 1):
            with st.container(border=True):
                col_title, col_meta = st.columns([3, 1.2])
                with col_title:
                    st.markdown(f"#### Step {idx}: 🔹 `{item.get('skill', 'Skill')}`")
                    st.write(item.get("description", ""))
                    if item.get("suggested_resource"):
                        st.caption(f"📖 **Recommended Resource:** {item.get('suggested_resource')}")
                with col_meta:
                    priority = item.get("priority", "High Priority")
                    if "high" in priority.lower():
                        st.error(f"🔥 {priority}")
                    else:
                        st.warning(f"⚡ {priority}")
                    st.write(f"⏱️ **Target:** `{item.get('timeframe', '2-3 Weeks')}`")
    else:
        st.success("🎉 All core required skills are present in the candidate profile!")

    st.markdown("---")

    # Section 11: Suggested Projects Based on Skill Gaps (Item 11)
    st.subheader("🛠️ 11. Suggested Portfolio Projects (Skill-Gap Focused)")
    st.caption("Hands-on proof-of-work project blueprints designed to demonstrate missing competencies to hiring managers:")

    projects = career_data.get("suggested_projects", [])
    if projects:
        for p_idx, proj in enumerate(projects, 1):
            with st.expander(f"🚀 Project {p_idx}: {proj['title']} ({proj.get('difficulty', 'Intermediate')})", expanded=True):
                st.write(proj.get("description", ""))
                st.markdown("**Suggested Tech Stack:**")
                st.write(" • ".join([f"`{t}`" for t in proj.get("tech_stack", [])]))
                
                steps = proj.get("implementation_steps", [])
                if steps:
                    st.markdown("**Step-by-Step Implementation Blueprint:**")
                    for s_num, step in enumerate(steps, 1):
                        st.markdown(f"{s_num}. {step}")
                st.caption("💡 **Recruiter Tip:** Publish this project to GitHub with a clean README, architecture diagram, and live demo link.")
    else:
        st.info("Portfolio project recommendations will appear here.")

    st.markdown("---")

    # Section 12 & 13: Interview Preparation
    st.subheader("🎙️ Interview Preparation & Mock Strategy")
    st.caption("Tailored technical probing questions and behavioral scenarios aligned with target role standards.")

    tab_tech, tab_hr = st.tabs(["💻 12. Technical Interview Questions", "🤝 13. HR & Behavioral Questions"])

    with tab_tech:
        st.markdown("#### Technical Deep-Dive Questions")
        st.caption("Probing both verified candidate strengths and identified skill gaps:")
        tech_questions = career_data.get("technical_interview_questions", [])
        if not tech_questions:
            # Fallback to general interview_preparation if specific key missing
            tech_questions = career_data.get("interview_preparation", [])

        if tech_questions:
            for idx, q_item in enumerate(tech_questions, 1):
                with st.container(border=True):
                    st.markdown(f"**Question {idx}: [{q_item.get('category', 'Technical Architecture')}]**")
                    st.markdown(f"#### *\"{q_item.get('question', '')}\"*")
                    
                    talking_pts = q_item.get("talking_points") or q_item.get("key_focus", "")
                    if talking_pts:
                        st.info(f"🎯 **Key Talking Points to Mention:** {talking_pts}")
                    if q_item.get("expected_depth"):
                        st.caption(f"🧠 **Interviewer Expected Depth:** {q_item.get('expected_depth')}")
        else:
            st.info("Technical interview questions will be generated upon analysis.")

    with tab_hr:
        st.markdown("#### HR & Behavioral Scenarios (STAR Methodology)")
        st.caption("Situational questions evaluating cultural fit, collaboration, and engineering ownership:")
        hr_questions = career_data.get("hr_interview_questions", [])

        if hr_questions:
            for idx, q_item in enumerate(hr_questions, 1):
                with st.container(border=True):
                    st.markdown(f"**Scenario {idx}: [{q_item.get('category', 'Engineering Ownership')}]**")
                    st.markdown(f"#### *\"{q_item.get('question', '')}\"*")
                    
                    star = q_item.get("star_guide", "")
                    if star:
                        st.success(f"🌟 **STAR Response Guide:** {star}")
        else:
            # Fallback behavioral items
            sample_hr = [
                {
                    "category": "Technical Trade-Offs",
                    "question": "Tell me about a time you had to balance delivering features quickly versus writing exhaustive test suites.",
                    "star_guide": "S: Project deadline pressure. T: Test coverage trade-off. A: Writing critical integration tests first. R: Shipped on time with zero regressions."
                },
                {
                    "category": "Continuous Learning",
                    "question": "How do you stay updated with rapid changes in AI and multi-agent development?",
                    "star_guide": "S: Rapidly evolving field. T: Staying current. A: Reading research papers, building hands-on POCs. R: Applied latest techniques to SmartHire AI."
                }
            ]
            for idx, q_item in enumerate(sample_hr, 1):
                with st.container(border=True):
                    st.markdown(f"**Scenario {idx}: [{q_item['category']}]**")
                    st.markdown(f"#### *\"{q_item['question']}\"*")
                    st.success(f"🌟 **STAR Response Guide:** {q_item['star_guide']}")
