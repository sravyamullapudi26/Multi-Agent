"""
SmartHire AI – Report Generation Engine (Phase 10)
Provides decoupled, production-ready report generation for Markdown and PDF formats.

Features:
- Decoupled from UI rendering code.
- Generates comprehensive Markdown (.md) reports with detailed formatting.
- Generates professional, multi-page PDF (.pdf) reports using fpdf2.
- Automatically injects precise generation timestamps.
- Sanitizes non-Latin characters to prevent PDF encoding crashes.
- Ensures data privacy: reports are generated in-memory and never exposed across sessions.
"""

import re
from datetime import datetime
from typing import Any, Dict, List
from fpdf import FPDF

from utils.matching_engine import MATCHING_ENGINE_DISCLAIMER


def sanitize_text_for_pdf(text: str) -> str:
    """
    Sanitizes Unicode characters and emojis for standard FPDF Latin-1 fonts,
    ensuring robust, crash-free PDF rendering.
    """
    if not text:
        return ""

    replacements = {
        "—": "-",
        "–": "-",
        "“": '"',
        "”": '"',
        "‘": "'",
        "’": "'",
        "•": "*",
        "🟢": "[Exact]",
        "🟡": "[Partial]",
        "🟠": "[Missing]",
        "✅": "[Yes]",
        "⚠️": "[Warning]",
        "❌": "[No]",
        "🎯": "[Target]",
        "💡": "[Tip]",
        "🚀": "[Project]",
        "✍️": "[Note]",
        "💪": "[Strength]",
        "🔍": "[Diagnosis]",
        "🔑": "[Keyword]",
        "📚": "[Roadmap]",
        "🛠️": "[Tools]",
        "🎙️": "[Interview]",
        "🏷️": "[Tag]",
        "🌟": "[STAR]",
    }
    cleaned = text
    for char, rep in replacements.items():
        cleaned = cleaned.replace(char, rep)

    # Encode to latin-1 with replace fallback for any untracked Unicode symbols
    return cleaned.encode("latin-1", "replace").decode("latin-1")


class SmartHirePDFReport(FPDF):
    """Custom styled PDF document for SmartHire AI reports."""

    def __init__(self, candidate_name: str, report_id: str, timestamp_str: str):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.candidate_name = sanitize_text_for_pdf(candidate_name)
        self.report_id = sanitize_text_for_pdf(report_id)
        self.timestamp_str = sanitize_text_for_pdf(timestamp_str)
        self.set_auto_page_break(auto=True, margin=18)

    def header(self):
        # Top banner accent
        self.set_fill_color(30, 58, 138)  # Deep Navy
        self.rect(0, 0, 210, 8, "F")

        self.set_font("Helvetica", "B", 10)
        self.set_text_color(71, 85, 105)  # Slate
        self.set_y(10)
        self.cell(0, 6, "SmartHire AI  |  Multi-Agent Resume Analysis & Career Roadmap", align="L", ln=False)
        self.set_font("Helvetica", "", 9)
        self.cell(0, 6, f"ID: {self.report_id}", align="R", ln=True)
        self.set_draw_color(226, 232, 240)
        self.line(10, 17, 200, 17)
        self.ln(3)

    def footer(self):
        self.set_y(-15)
        self.set_draw_color(226, 232, 240)
        self.line(10, 282, 200, 282)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 6, f"Generated: {self.timestamp_str}  *  Confidential  *  Not an official ATS score", align="L", ln=False)
        self.cell(0, 6, f"Page {self.page_no()}/{{nb}}", align="R", ln=False)

    def chapter_title(self, title: str, icon_tag: str = ""):
        self.ln(2)
        self.set_fill_color(241, 245, 249)  # Light Slate Tint
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(15, 23, 42)     # Dark Slate
        display_text = f" {icon_tag} {sanitize_text_for_pdf(title)}" if icon_tag else f" {sanitize_text_for_pdf(title)}"
        self.cell(0, 8, display_text, fill=True, ln=True)
        self.ln(2)

    def section_subheading(self, subheading: str):
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(30, 58, 138)
        self.cell(0, 6, sanitize_text_for_pdf(subheading), ln=True)
        self.ln(1)

    def bullet(self, bold_prefix: str, text: str):
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(15, 23, 42)
        clean_prefix = sanitize_text_for_pdf(bold_prefix)
        clean_text = sanitize_text_for_pdf(text)
        self.cell(4, 5, "-", ln=False)
        if clean_prefix:
            self.cell(self.get_string_width(clean_prefix) + 2, 5, clean_prefix, ln=False)
        self.set_font("Helvetica", "", 9)
        self.set_text_color(51, 65, 85)
        self.multi_cell(0, 5, clean_text)
        self.ln(1)


def generate_markdown_report(analysis: Dict[str, Any]) -> str:
    """
    Generates a complete, publication-ready Markdown report incorporating
    candidate profile, job criteria, competency matching, review diagnosis,
    career roadmap, and precise timestamp.
    """
    cand_name = analysis.get("candidate_name", "Applicant")
    file_name = analysis.get("file_name", "resume.pdf")
    file_size = analysis.get("file_size", "N/A")
    report_id = analysis.get("id", "RES-001")
    target_role = analysis.get("target_role", "Target Role Evaluated")
    score = analysis.get("match_score", 0)
    grade = analysis.get("match_grade", "Assessment Completed")
    mand_score = analysis.get("mandatory_score", score)
    pref_score = analysis.get("preferred_score", score)
    mand_weight = analysis.get("mandatory_weight", 0.70)
    pref_weight = analysis.get("preferred_weight", 0.30)
    formula_expl = analysis.get("formula_explanation", "70% Mandatory / 30% Preferred weighting")
    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S Local")
    disclaimer = analysis.get("disclaimer", MATCHING_ENGINE_DISCLAIMER)

    # Candidate profile items
    profile = analysis.get("candidate_profile", {})
    education = profile.get("education", ["Degrees and institutions extracted from document."])
    experience = profile.get("work_experience", ["Professional roles and project engineering experience."])
    tech_skills = profile.get("technical_skills", analysis.get("matching_skills", []))
    certifications = profile.get("certifications", ["Professional credentials."])

    # Job requirements items
    job_reqs = analysis.get("job_requirements", {})
    req_skills = job_reqs.get("required_skills", analysis.get("matching_skills", []))
    pref_skills = job_reqs.get("preferred_skills", analysis.get("missing_skills", []))
    exp_req = job_reqs.get("experience_requirements", "Experience matching role seniority.")
    responsibilities = job_reqs.get("core_responsibilities", ["System architecture, development, and testing."])

    # Competency breakdown
    matching_skills = analysis.get("matching_skills", [])
    missing_skills = analysis.get("missing_skills", [])
    partial_matches = analysis.get("partial_matches", [])
    missing_keywords = analysis.get("missing_keywords", [])

    # Review diagnosis
    strengths = analysis.get("resume_strengths", [])
    weaknesses = analysis.get("resume_weaknesses", [])
    improvements = analysis.get("improvement_recommendations", [])
    summary_suggestions = analysis.get("professional_summary_suggestions", [])
    project_suggestions = analysis.get("project_description_suggestions", [])

    # Career guidance
    career = analysis.get("career_recommendations", {})
    roadmap = career.get("skills_to_learn", [])
    projects = career.get("suggested_projects", [])
    tech_questions = career.get("technical_interview_questions", career.get("interview_preparation", []))
    hr_questions = career.get("hr_interview_questions", [])
    verdict = career.get("final_hiring_recommendation", "Role Alignment Verified")

    # Format project bullets section
    proj_enhancement_md = ""
    for p in project_suggestions:
        proj_enhancement_md += f"""
#### {p.get('project_name', 'Project')}
- **Original Phrasing:** _{p.get('original_bullet', '')}_
- **Enhanced Google XYZ Bullet:** **{p.get('improved_bullet', '')}**
- *Formula Breakdown:* `{p.get('formula_applied', '')}`
"""

    # Format roadmap
    roadmap_md = ""
    for idx, r in enumerate(roadmap, 1):
        roadmap_md += f"{idx}. **{r.get('skill', 'Skill')}** ({r.get('priority', 'High Priority')} | Target: `{r.get('timeframe', '2-3 Weeks')}`): {r.get('description', '')}\n   - *Resource:* _{r.get('suggested_resource', 'Official docs and tutorials.')}_\n"

    # Format projects
    projects_md = ""
    for idx, p in enumerate(projects, 1):
        projects_md += f"#### Project {idx}: {p.get('title', 'Portfolio Project')} ({p.get('difficulty', 'Intermediate')})\n"
        projects_md += f"{p.get('description', '')}\n\n"
        projects_md += f"- **Tech Stack:** {', '.join(f'`{t}`' for t in p.get('tech_stack', []))}\n"
        steps = p.get("implementation_steps", [])
        if steps:
            projects_md += "- **Implementation Steps:**\n"
            for s in steps:
                projects_md += f"  - {s}\n"
        projects_md += "\n"

    # Format technical questions
    tech_q_md = ""
    for idx, q in enumerate(tech_questions, 1):
        tech_q_md += f"{idx}. **[{q.get('category', 'Technical Architecture')}]** *\"{q.get('question', '')}\"*\n"
        tech_q_md += f"   - **Key Focus:** {q.get('talking_points', q.get('key_focus', ''))}\n"

    # Format HR questions
    hr_q_md = ""
    for idx, q in enumerate(hr_questions, 1):
        hr_q_md += f"{idx}. **[{q.get('category', 'Behavioral & Leadership')}]** *\"{q.get('question', '')}\"*\n"
        hr_q_md += f"   - **STAR Guide:** {q.get('star_guide', '')}\n"

    md_content = f"""# SmartHire AI – Multi-Agent Resume Analysis Report

> **Confidential Candidate Evaluation Report**  
> **Report ID:** `{report_id}`  
> **Generated Timestamp:** `{timestamp_str}`  
> **Candidate Name:** `{cand_name}`  
> **Evaluated Document:** `{file_name}` ({file_size})  
> **Target Role:** `{target_role}`  

---

### Notice & Methodology
*{disclaimer}*

---

## 1. Executive Summary & Competency Alignment Score

- **Overall Match Score:** **`{score}%`** ({grade})
- **Mandatory Requirements Alignment ({int(mand_weight*100)}% weight):** `{mand_score:.1f}%`
- **Preferred Qualifications Alignment ({int(pref_weight*100)}% weight):** `{pref_score:.1f}%`
- **Executive Verdict:** **`{verdict}`**
- **Scoring Formula:** `{formula_expl}`

---

## 2. Verified Candidate Profile & Target Job Criteria

### A. Candidate Profile (Extracted from Resume)
- **Education:**
{chr(10).join(['  - ' + e for e in education])}
- **Verified Technical Skills:**
{chr(10).join(['  - ' + s for s in tech_skills])}
- **Documented Experience & Projects:**
{chr(10).join(['  - ' + exp for exp in experience])}

### B. Target Job Requirements (Extracted from Job Description)
- **Target Role:** {target_role}
- **Experience Requirement:** {exp_req}
- **Must-Have Mandatory Skills:** {', '.join(req_skills)}
- **Preferred / Nice-to-Have Skills:** {', '.join(pref_skills)}
- **Core Responsibilities:**
{chr(10).join(['  - ' + r for r in responsibilities])}

---

## 3. Skill Gap & Missing Keyword Analysis

### A. Exact Matching Skills (100% Credit Awarded)
{chr(10).join(['- ' + s for s in matching_skills]) if matching_skills else '- None detected.'}

### B. Partially Demonstrated Skills (50% Partial Credit Awarded)
{chr(10).join([f'- **{t}** (partially matched with resume skill `{m}`)' for t, m in partial_matches]) if partial_matches else '- None.'}

### C. Missing Skills (0% Credit Awarded)
{chr(10).join(['- ' + s for s in missing_skills]) if missing_skills else '- None (All satisfied!)'}

### D. Missing Keyword Analysis (ATS Optimization)
*Keywords, acronyms, and industry tools present in the job posting but missing from the resume:*
{chr(10).join(['- `' + kw + '`' for kw in missing_keywords]) if missing_keywords else '- All key industry keywords detected.'}

---

## 4. Deep Resume Diagnosis & Actionable Enhancements

### A. Verified Resume Strengths
{chr(10).join(['- ' + s for s in strengths])}

### B. Diagnosed Resume Weaknesses & Gaps
{chr(10).join(['- ' + w for w in weaknesses])}

### C. Actionable Improvement Recommendations
{chr(10).join(['- ' + i for i in improvements])}

### D. Professional Summary / Elevator Pitch Suggestions
{chr(10).join([f'{idx}. _{s}_' for idx, s in enumerate(summary_suggestions, 1)])}

### E. Project Description Enhancements (Google XYZ Formula)
{proj_enhancement_md}

---

## 5. Personalized Career Roadmap & Interview Preparation

### A. Personalized Upskilling Roadmap
{roadmap_md}

### B. Suggested Portfolio Projects (Skill-Gap Focused)
{projects_md}

### C. Technical Interview Preparation
{tech_q_md}

### D. HR & Behavioral Interview Preparation (STAR Methodology)
{hr_q_md}

---
*SmartHire AI v1.0 • Built with Python, Streamlit, and CrewAI • End of Report*
"""
    return md_content.strip()


def generate_pdf_report(analysis: Dict[str, Any]) -> bytes:
    """
    Generates a beautifully structured, multi-page PDF report using fpdf2.
    Decoupled from UI rendering code. Returns raw PDF bytes for downloading.
    """
    cand_name = analysis.get("candidate_name", "Applicant")
    report_id = analysis.get("id", "RES-001")
    target_role = analysis.get("target_role", "Target Role Evaluated")
    score = analysis.get("match_score", 0)
    grade = analysis.get("match_grade", "Assessment Completed")
    mand_score = analysis.get("mandatory_score", score)
    pref_score = analysis.get("preferred_score", score)
    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    pdf = SmartHirePDFReport(candidate_name=cand_name, report_id=report_id, timestamp_str=timestamp_str)
    pdf.alias_nb_pages()
    pdf.add_page()

    # Title Card
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 8, "SmartHire AI Candidate Evaluation Report", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(0, 5, f"Candidate: {sanitize_text_for_pdf(cand_name)}  |  Target Role: {sanitize_text_for_pdf(target_role)}", ln=True)
    pdf.ln(2)

    # Disclaimer Callout Box
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(203, 213, 225)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(100, 116, 139)
    pdf.multi_cell(0, 4, sanitize_text_for_pdf(f"Non-ATS Notice: {MATCHING_ENGINE_DISCLAIMER}"), fill=True, border=1)
    pdf.ln(4)

    # 1. Executive Summary & Scoring
    pdf.chapter_title("1. Executive Competency Alignment Score", "[1]")
    pdf.set_fill_color(238, 242, 255)  # Light Indigo
    pdf.set_draw_color(199, 210, 254)
    pdf.rect(10, pdf.get_y(), 190, 18, "FD")
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(30, 58, 138)
    pdf.set_xy(15, pdf.get_y() + 3)
    pdf.cell(60, 6, f"Overall Score: {score}%", ln=False)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(60, 6, f"Alignment: {sanitize_text_for_pdf(grade)}", ln=False)
    career = analysis.get("career_recommendations", {})
    verdict = career.get("final_hiring_recommendation", "Role Alignment Verified")
    pdf.cell(60, 6, f"Verdict: {sanitize_text_for_pdf(verdict)}", ln=True)

    pdf.set_xy(15, pdf.get_y() + 1)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(0, 5, f"Mandatory Criteria (70%): {mand_score:.1f}%   |   Preferred Criteria (30%): {pref_score:.1f}%", ln=True)
    pdf.ln(6)

    # 2. Candidate Profile & Job Criteria
    pdf.chapter_title("2. Profile & Job Criteria Breakdown", "[2]")
    pdf.section_subheading("A. Extracted Candidate Profile")
    profile = analysis.get("candidate_profile", {})
    education = profile.get("education", ["Degrees and institutions extracted from document."])
    for edu in education[:2]:
        pdf.bullet("Education:", edu)
    exp_items = profile.get("work_experience", ["Professional software experience."])
    for exp in exp_items[:2]:
        pdf.bullet("Experience:", exp)

    pdf.ln(2)
    pdf.section_subheading("B. Target Job Requirements")
    job_reqs = analysis.get("job_requirements", {})
    req_skills = job_reqs.get("required_skills", analysis.get("matching_skills", []))
    pref_skills = job_reqs.get("preferred_skills", analysis.get("missing_skills", []))
    pdf.bullet("Required Skills:", ", ".join(req_skills[:8]))
    pdf.bullet("Preferred Skills:", ", ".join(pref_skills[:6]))
    pdf.ln(2)

    # 3. Skill Gap & Missing Keywords
    pdf.chapter_title("3. Skill Matching & Missing Keyword Analysis", "[3]")
    matching_skills = analysis.get("matching_skills", [])
    pdf.bullet("Exact Matches (100%):", ", ".join(matching_skills) if matching_skills else "None")
    partial_matches = analysis.get("partial_matches", [])
    if partial_matches:
        partial_strs = [f"{t} (via {m})" for t, m in partial_matches]
        pdf.bullet("Partial Matches (50%):", ", ".join(partial_strs))
    missing_skills = analysis.get("missing_skills", [])
    pdf.bullet("Missing Skills (0%):", ", ".join(missing_skills) if missing_skills else "None")
    missing_kw = analysis.get("missing_keywords", [])
    if missing_kw:
        pdf.bullet("Missing Keywords (ATS):", ", ".join(missing_kw))
    pdf.ln(2)

    # 4. Resume Review Diagnosis & Enhancements
    pdf.chapter_title("4. Resume Review Diagnosis & Actionable Enhancements", "[4]")
    pdf.section_subheading("A. Verified Strengths")
    for s in analysis.get("resume_strengths", [])[:3]:
        pdf.bullet("+", s)

    pdf.ln(1)
    pdf.section_subheading("B. Diagnosed Weaknesses & Areas for Growth")
    for w in analysis.get("resume_weaknesses", [])[:3]:
        pdf.bullet("-", w)

    pdf.ln(1)
    pdf.section_subheading("C. Actionable Improvement Recommendations")
    for r in analysis.get("improvement_recommendations", [])[:3]:
        pdf.bullet("*", r)

    # Project Description Rewrites (Google XYZ Formula)
    proj_suggs = analysis.get("project_description_suggestions", [])
    if proj_suggs:
        pdf.ln(1)
        pdf.section_subheading("D. Project Rewrites (Google XYZ Formula)")
        for p in proj_suggs[:2]:
            pdf.bullet(f"{p.get('project_name', 'Project')}:", p.get('improved_bullet', ''))

    pdf.ln(2)

    # 5. Career Roadmap & Interview Prep
    pdf.chapter_title("5. Career Upskilling Roadmap & Interview Preparation", "[5]")
    pdf.section_subheading("A. Targeted Learning Roadmap")
    roadmap = career.get("skills_to_learn", [])
    for r in roadmap[:3]:
        pdf.bullet(f"{r.get('skill', '')} ({r.get('timeframe', '')}):", r.get('description', ''))

    pdf.ln(1)
    pdf.section_subheading("B. Suggested Portfolio Projects")
    projects = career.get("suggested_projects", [])
    for proj in projects[:2]:
        pdf.bullet(f"{proj.get('title', '')}:", proj.get('description', ''))

    pdf.ln(1)
    pdf.section_subheading("C. Technical & Behavioral Interview Questions")
    tech_qs = career.get("technical_interview_questions", career.get("interview_preparation", []))
    for idx, q in enumerate(tech_qs[:2], 1):
        pdf.bullet(f"Tech Q{idx}:", q.get('question', ''))
    hr_qs = career.get("hr_interview_questions", [])
    for idx, q in enumerate(hr_qs[:2], 1):
        pdf.bullet(f"HR Q{idx}:", q.get('question', ''))

    return bytes(pdf.output())
