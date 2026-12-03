"""
SmartHire AI – Task Definitions (Phase 6)
Defines the five sequential tasks for the multi-agent resume analysis pipeline:
1. parse_resume_task: Extracts factual candidate profile.
2. analyze_job_task: Extracts structured job requirements.
3. match_skills_task: Compares resume and job requirements (context from Tasks 1 & 2).
4. review_resume_task: Reviews resume quality and impact (context from Tasks 1 & 3).
5. career_advice_task: Develops learning roadmap & interview prep (context from Tasks 1, 2 & 3).

Includes Pydantic schemas for structured data validation and anti-hallucination guardrails.
"""

import os
from pathlib import Path
from typing import List, Optional
from pydantic import BaseModel, Field

# Ensure writable local storage directory for CrewAI credentials
local_storage = Path(__file__).resolve().parent.parent / ".localappdata"
local_storage.mkdir(parents=True, exist_ok=True)
try:
    cred_test = Path(os.environ.get("LOCALAPPDATA", "")) / "crewai" / "credentials"
    cred_test.mkdir(parents=True, exist_ok=True)
except Exception:
    os.environ["LOCALAPPDATA"] = str(local_storage)

from crewai import Task
from agents.resume_agents import (
    resume_parser,
    job_analyzer,
    skill_matcher,
    resume_reviewer,
    career_advisor,
)


# ============================================================================
# Structured Pydantic Schemas for Task Outputs
# ============================================================================

class CandidateProfile(BaseModel):
    """Structured candidate profile extracted strictly from resume text."""
    candidate_name: str = Field(description="Full name of the candidate or 'Not Provided'")
    contact_information: Optional[str] = Field(default=None, description="Email, phone, or location if present")
    education: List[str] = Field(default_factory=list, description="Degrees, institutions, and graduation years")
    technical_skills: List[str] = Field(default_factory=list, description="Explicitly mentioned technical skills & tools")
    soft_skills: List[str] = Field(default_factory=list, description="Explicitly mentioned soft skills & interpersonal traits")
    work_experience: List[str] = Field(default_factory=list, description="Job titles, companies, and roles explicitly held")
    projects: List[str] = Field(default_factory=list, description="Key projects explicitly detailed in the resume")
    certifications: List[str] = Field(default_factory=list, description="Formal certifications or professional credentials")


class JobRequirements(BaseModel):
    """Structured job requirements extracted from job posting."""
    target_role: str = Field(description="Job title or target role name")
    required_technical_skills: List[str] = Field(default_factory=list, description="Must-have required technical skills")
    preferred_skills: List[str] = Field(default_factory=list, description="Nice-to-have or preferred skills and tools")
    qualifications: List[str] = Field(default_factory=list, description="Educational degrees and credential requirements")
    experience_requirements: str = Field(description="Years of experience and seniority level required")
    core_responsibilities: List[str] = Field(default_factory=list, description="Top key duties and responsibilities")


class SkillMatchReport(BaseModel):
    """Comparative analysis of candidate capabilities vs. job demands."""
    match_score_percentage: int = Field(ge=0, le=100, description="Overall compatibility score from 0 to 100")
    matching_skills: List[str] = Field(default_factory=list, description="Skills verified in both resume and job requirements")
    missing_skills: List[str] = Field(default_factory=list, description="Required skills absent from candidate resume")
    partially_matched_skills: List[str] = Field(default_factory=list, description="Skills where candidate shows adjacent or partial experience")
    missing_keywords: List[str] = Field(default_factory=list, description="Critical industry keywords, acronyms, and search terms from the job posting missing in the resume")
    evidence_and_justification: str = Field(description="Detailed objective reasoning explaining the calculated score")


class ResumeReviewReport(BaseModel):
    """Review of resume content, presentation, and bullet-point enhancements."""
    overall_presentation_score: str = Field(description="Qualitative assessment of resume quality (e.g. Strong, Needs Work)")
    resume_strengths: List[str] = Field(default_factory=list, description="Verified candidate strengths and well-articulated achievements")
    identified_weaknesses: List[str] = Field(default_factory=list, description="Vague bullet points, formatting gaps, or missing metrics")
    actionable_improvements: List[str] = Field(default_factory=list, description="Concrete suggestions to strengthen the resume")
    professional_summary_suggestions: List[str] = Field(default_factory=list, description="Tailored professional summary or elevator pitch suggestions grounded in real background")
    suggested_project_descriptions: List[str] = Field(default_factory=list, description="Rewritten high-impact project descriptions based on real experience")


class CareerAdvisoryPlan(BaseModel):
    """Strategic career guidance, upskilling roadmap, and interview prep."""
    learning_roadmap: List[str] = Field(default_factory=list, description="Prioritized skills and resources to bridge missing gaps")
    suggested_projects: List[str] = Field(default_factory=list, description="Portfolio project ideas addressing the skill deficiencies")
    technical_interview_questions: List[str] = Field(default_factory=list, description="Targeted technical questions based on candidate background and gaps")
    hr_behavioral_interview_questions: List[str] = Field(default_factory=list, description="Behavioral / situational questions assessing role readiness")
    final_hiring_recommendation: str = Field(description="Executive verdict: Strong Hire, Potential Hire, or Not a Fit")


# ============================================================================
# Task 1: Resume Parsing Task
# ============================================================================
parse_resume_task = Task(
    description="""
    Carefully read and analyze the following extracted resume text:
    
    --- RESUME TEXT START ---
    {resume_text}
    --- RESUME TEXT END ---

    Extract and organize the factual information into structured sections:
    1. Candidate Name and Contact Details
    2. Education (Degrees, majors, universities, graduation dates)
    3. Technical Skills (Programming languages, frameworks, libraries, tools)
    4. Soft Skills (Leadership, teamwork, communication)
    5. Work Experience (Company, title, dates, primary duties)
    6. Projects (Project names, technologies used, descriptions)
    7. Certifications & Licensures

    CRITICAL ANTI-HALLUCINATION INSTRUCTION:
    Extract ONLY information that is explicitly written in the resume text above.
    Do NOT invent, assume, extrapolate, or guess missing information.
    If a section, skill, or certification is absent, explicitly state: 'Not Provided in Resume'.
    """,
    expected_output="""
    A comprehensive, structured markdown profile of the candidate containing:
    - Candidate Name & Contact
    - Education History
    - Technical Skills
    - Soft Skills
    - Work Experience
    - Key Projects
    - Certifications
    With strict fidelity to the supplied text.
    """,
    agent=resume_parser,
)


# ============================================================================
# Task 2: Job Description Analysis Task
# ============================================================================
analyze_job_task = Task(
    description="""
    Analyze the following target job description:

    --- JOB DESCRIPTION START ---
    {job_description}
    --- JOB DESCRIPTION END ---

    Extract and categorize the core hiring requirements:
    1. Target Job Title and Role Overview
    2. Mandatory / Required Technical Skills (Must-Haves)
    3. Preferred / Nice-to-Have Skills
    4. Required Educational Qualifications & Degrees
    5. Required Experience Level (Years of experience, seniority)
    6. Core Job Duties and Responsibilities

    Ensure a strict distinction between required (essential) skills and preferred (optional) skills.
    """,
    expected_output="""
    A structured breakdown of the job description detailing:
    - Target Role Title
    - Mandatory Required Skills
    - Preferred Skills
    - Educational Qualifications
    - Experience Requirements
    - Primary Responsibilities
    """,
    agent=job_analyzer,
)


# ============================================================================
# Task 3: Skill Matching Task
# ============================================================================
match_skills_task = Task(
    description="""
    Compare the parsed Candidate Profile (from Task 1) against the target Job Requirements (from Task 2).

    Perform a rigorous, objective competency comparison using the SmartHire Matching Engine rules:
    1. Skill Normalization: Normalize candidate and requirement skill names (e.g. 'py'/'python3' -> 'Python', 'k8s' -> 'Kubernetes', 'c++' -> 'C++').
    2. Categorization:
       - Matching Skills: Exact Matches (100% credit) explicitly evidenced in the candidate resume that match the job criteria.
       - Partially Matched Skills: Partial Matches (50% credit) where the candidate exhibits directly related or foundational tooling (e.g. PyTorch when Deep Learning is required).
       - Missing Skills: Critical requirements (0% credit) with no evidence in the candidate resume.
    3. Missing Keyword Analysis:
       - Identify critical search terms, acronyms, and core domain keywords from the job posting that are completely absent from the resume text.
    4. Weighted Scoring Formula:
       - Distinguish Mandatory Skills (higher weight: 70%) from Preferred Skills (lower weight: 30%).
       - Mandatory Score = (Sum of Awarded Mandatory Credits / Total Mandatory Skills) * 100
       - Preferred Score = (Sum of Awarded Preferred Credits / Total Preferred Skills) * 100
       - Final Match Score = (0.70 * Mandatory Score) + (0.30 * Preferred Score)
    5. Anti-Hallucination Guardrail:
       NEVER count a skill as demonstrated solely because it might be inferred. Require explicit textual evidence from the resume.
    6. Non-ATS Disclaimer:
       Explicitly state that this is an objective competency alignment score and NOT an official or certified proprietary ATS score.
    """,
    expected_output="""
    A detailed Skill Gap Analysis report containing:
    - Transparent Weighted Competency Score (0-100%) with formula breakdown
    - Mandatory Skills alignment vs. Preferred Skills alignment
    - List of Exact Matching Skills with cited resume evidence
    - List of Partial Matches (awarded 50% partial credit)
    - List of Missing Skills (critical gaps)
    - Missing Keyword Analysis for ATS optimization
    - Non-ATS Evaluation Disclaimer
    """,
    agent=skill_matcher,
    context=[parse_resume_task, analyze_job_task],
)


# ============================================================================
# Task 4: Resume Review Task
# ============================================================================
review_resume_task = Task(
    description="""
    Review the original candidate resume and the Skill Gap Analysis from previous tasks.

    Deliver high-value, constructive resume improvement feedback across 5 structured areas:
    1. Resume Strengths: Highlight standout verified achievements, genuine technical depth, and well-structured sections.
    2. Resume Weaknesses: Pinpoint vague descriptions, passive language, unquantified bullets, or formatting gaps.
    3. Actionable Resume Improvement Recommendations: Concrete, beginner-friendly advice to optimize readability and recruiter impact.
    4. Professional Summary Improvement Suggestions: Craft 2-3 polished elevator pitch / professional summary options grounded strictly in the candidate's real verified background.
    5. Project Description Enhancements: Rewrite 2-3 project bullet points using Google's XYZ formula:
       'Accomplished [X] as measured by [Y], by doing [Z]' with strong action verbs.

    CRITICAL GUARDRAIL:
    Polish and elevate only the candidate's REAL stated experience.
    NEVER fabricate unearned accomplishments, fake roles, unverified tools, or fictitious metrics.
    """,
    expected_output="""
    A professional Resume Review and Enhancement report containing:
    - Verified Candidate Strengths
    - Identified Resume Weaknesses & Gaps
    - Actionable Improvement Recommendations
    - Professional Summary Improvement Suggestions
    - Rewritten high-impact project bullet points based on the candidate's genuine achievements
    """,
    agent=resume_reviewer,
    context=[parse_resume_task, match_skills_task],
)


# ============================================================================
# Task 5: Career Advice Task
# ============================================================================
career_advice_task = Task(
    description="""
    Using the candidate's background, target job description, and skill gap findings,
    create a comprehensive career advancement and interview preparation strategy:

    1. Personalized Learning Roadmap: A step-by-step upskilling plan prioritizing the missing skills,
       with estimated timeframes and curated learning resources (courses, documentation, books).
    2. Suggested Portfolio Projects Based on Skill Gaps: 2-3 hands-on, realistic project ideas specifically designed
       to demonstrate mastery of the missing skills to hiring managers, with tech stacks and implementation steps.
    3. Technical Interview Questions: 4-5 targeted technical interview questions testing both the candidate's
       stated skills and probing identified skill gaps, along with key points a strong answer should cover.
    4. HR & Behavioral Interview Questions: 3-4 situational / behavioral questions evaluating cultural fit,
       problem solving, and collaboration, with STAR method guidance.
    5. Final Hiring Recommendation: An executive verdict (Strong Hire, Potential Hire, or Not a Fit)
       with clear summary rationale.
    """,
    expected_output="""
    A strategic Career Advisory and Interview Preparation report containing:
    - Prioritized Skills Learning Roadmap with timeframes and resources
    - Practical Portfolio Project Suggestions targeted at skill gaps
    - Tailored Technical & Behavioral Interview Questions with evaluation criteria
    - Executive Hiring Recommendation & Readiness Verdict
    """,
    agent=career_advisor,
    context=[parse_resume_task, analyze_job_task, match_skills_task],
)


def get_all_tasks() -> list[Task]:
    """Returns a list of all five configured SmartHire AI tasks in sequence."""
    return [
        parse_resume_task,
        analyze_job_task,
        match_skills_task,
        review_resume_task,
        career_advice_task,
    ]
