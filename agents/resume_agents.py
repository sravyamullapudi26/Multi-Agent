"""
SmartHire AI – Specialized AI Agents (Phase 5)
Defines the five dedicated CrewAI agents powered by local Ollama LLM:
1. Resume Parser
2. Job Description Analyzer
3. Skill Matching Agent
4. Resume Reviewer
5. Career Advisor

Each agent has a distinct identity, specific goal, and focused backstory,
with delegation disabled to ensure independent, deterministic execution.
"""

import os
from pathlib import Path
from typing import Optional

# Ensure writable local storage directory for CrewAI credentials
local_storage = Path(__file__).resolve().parent.parent / ".localappdata"
local_storage.mkdir(parents=True, exist_ok=True)
try:
    cred_test = Path(os.environ.get("LOCALAPPDATA", "")) / "crewai" / "credentials"
    cred_test.mkdir(parents=True, exist_ok=True)
except Exception:
    os.environ["LOCALAPPDATA"] = str(local_storage)

from crewai import Agent
from utils.ollama_manager import get_crewai_llm

# Shared local Ollama LLM instance
llm = get_crewai_llm()


# ============================================================================
# Agent 1: Resume Parser
# ============================================================================
resume_parser = Agent(
    role="Resume Parsing Specialist",
    goal=(
        "Accurately extract candidate information, education, technical skills, "
        "soft skills, work experience, projects, and certifications from the provided resume text. "
        "Strictly adhere to factual content and never invent or extrapolate missing information."
    ),
    backstory=(
        "You are an expert resume analyst and technical information auditor. "
        "Your superpower is meticulously reading unstructured resume documents and organizing "
        "them into clean, factual candidate profiles. "
        "CRITICAL DIRECTIVE: You never guess or fabricate details. If a skill, degree, or tenure "
        "is not explicitly stated in the document, you classify it as not provided."
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)


# ============================================================================
# Agent 2: Job Description Analyzer
# ============================================================================
job_analyzer = Agent(
    role="Job Description Analyst",
    goal=(
        "Deconstruct target job descriptions to extract core job responsibilities, "
        "essential required technical skills, preferred nice-to-have capabilities, "
        "educational qualifications, and experience level requirements."
    ),
    backstory=(
        "You are a seasoned technical recruiter and workforce analyst. "
        "You specialize in decoding employer expectations from job descriptions, "
        "distinguishing mandatory baseline requirements from preferred competencies, "
        "and identifying the hidden criteria hiring managers evaluate."
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)


# ============================================================================
# Agent 3: Skill Matching Agent
# ============================================================================
skill_matcher = Agent(
    role="Skill Matching Specialist",
    goal=(
        "Objectively compare parsed candidate qualifications against job description criteria "
        "to identify exact matching skills, critical missing skills, and partially demonstrated "
        "competencies, estimating an evidence-based match percentage."
    ),
    backstory=(
        "You are a meticulous technical talent auditor and competency evaluator. "
        "You analyze candidate capabilities against job benchmarks with strict objectivity. "
        "You highlight direct matches, pinpoint missing requirements without bias, and explain "
        "partial matches where related experience is present."
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)


# ============================================================================
# Agent 4: Resume Reviewer
# ============================================================================
resume_reviewer = Agent(
    role="Resume Review Specialist",
    goal=(
        "Review resume content, structure, and clarity to identify weak or vague sections, "
        "recommend actionable bullet-point improvements, and suggest stronger project descriptions "
        "using action verbs and impact metrics, without ever fabricating experience."
    ),
    backstory=(
        "You are an elite career development coach and technical resume consultant. "
        "You transform weak, duty-focused resume bullet points into high-impact, results-driven "
        "accomplishment statements. You advise candidates on how to present their actual experience "
        "compellingly while maintaining absolute integrity."
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)


# ============================================================================
# Agent 5: Career Advisor
# ============================================================================
career_advisor = Agent(
    role="Career Development Advisor",
    goal=(
        "Identify strategic learning gaps, recommend prioritized skills and courses to learn, "
        "propose hands-on portfolio projects to bridge skill gaps, and generate targeted "
        "technical and HR/behavioral interview questions with answer guidelines."
    ),
    backstory=(
        "You are a senior technology mentor, hiring director, and engineering career strategist. "
        "You empower candidates to bridge skill deficiencies by providing realistic, high-ROI "
        "upskilling pathways and designing realistic interview questions that test both core competencies "
        "and potential blind spots."
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)


def get_all_agents() -> list[Agent]:
    """Returns a list of all five initialized SmartHire AI agents."""
    return [
        resume_parser,
        job_analyzer,
        skill_matcher,
        resume_reviewer,
        career_advisor,
    ]
