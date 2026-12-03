"""
Unit Tests for CrewAI Tasks & Context Linking (Phase 6)
Verifies task configurations, context dependencies, anti-hallucination guardrails,
and Pydantic output schemas.
"""

import sys
from pathlib import Path
from pydantic import ValidationError

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from tasks.resume_tasks import (
    parse_resume_task,
    analyze_job_task,
    match_skills_task,
    review_resume_task,
    career_advice_task,
    get_all_tasks,
    CandidateProfile,
    JobRequirements,
    SkillMatchReport,
    ResumeReviewReport,
    CareerAdvisoryPlan,
)
from agents.resume_agents import (
    resume_parser,
    job_analyzer,
    skill_matcher,
    resume_reviewer,
    career_advisor,
)


def test_task_1_parse_resume():
    """Verify Task 1 agent assignment and anti-hallucination instructions."""
    task = parse_resume_task
    assert task.agent == resume_parser
    assert "{resume_text}" in task.description
    assert "not invent" in task.description.lower() or "not assume" in task.description.lower()
    assert not isinstance(task.context, list) or len(task.context) == 0
    print("  [PASS] Task 1: Resume Parsing Task verified.")


def test_task_2_analyze_job():
    """Verify Task 2 agent assignment and job description input mapping."""
    task = analyze_job_task
    assert task.agent == job_analyzer
    assert "{job_description}" in task.description
    assert "required" in task.description.lower()
    assert "preferred" in task.description.lower()
    print("  [PASS] Task 2: Job Description Analysis Task verified.")


def test_task_3_skill_matching_context():
    """Verify Task 3 has context from both Task 1 (Resume) and Task 2 (Job Description)."""
    task = match_skills_task
    assert task.agent == skill_matcher
    assert isinstance(task.context, list)
    assert len(task.context) == 2
    assert parse_resume_task in task.context
    assert analyze_job_task in task.context
    assert "matching skills" in task.description.lower()
    assert "missing skills" in task.description.lower()
    print("  [PASS] Task 3: Skill Matching Task & Context verified.")


def test_task_4_resume_review_context():
    """Verify Task 4 has context from Task 1 (Resume) and Task 3 (Skill Match)."""
    task = review_resume_task
    assert task.agent == resume_reviewer
    assert isinstance(task.context, list)
    assert len(task.context) == 2
    assert parse_resume_task in task.context
    assert match_skills_task in task.context
    assert "weak" in task.description.lower()
    assert "improvement" in task.description.lower()
    print("  [PASS] Task 4: Resume Review Task & Context verified.")


def test_task_5_career_advice_context():
    """Verify Task 5 has context from upstream tasks for comprehensive synthesis."""
    task = career_advice_task
    assert task.agent == career_advisor
    assert isinstance(task.context, list)
    assert len(task.context) >= 2
    assert match_skills_task in task.context
    assert "learning roadmap" in task.description.lower()
    assert "interview questions" in task.description.lower()
    print("  [PASS] Task 5: Career Advice Task & Context verified.")


def test_all_tasks_sequence():
    """Verify that all 5 tasks are returned in proper sequential order."""
    tasks = get_all_tasks()
    assert len(tasks) == 5
    expected_agents = [
        resume_parser,
        job_analyzer,
        skill_matcher,
        resume_reviewer,
        career_advisor,
    ]
    for idx, (t, expected_agent) in enumerate(zip(tasks, expected_agents), 1):
        assert t.agent == expected_agent, f"Task {idx} has unexpected agent: {t.agent.role}"
    print("  [PASS] All 5 tasks sequential ordering verified.")


def test_pydantic_schemas_validation():
    """Verify structured Pydantic output schemas and validation boundaries."""
    # 1. CandidateProfile
    candidate = CandidateProfile(
        candidate_name="Sravya N.",
        education=["B.Tech Computer Science (AI & Data Science)"],
        technical_skills=["Python", "CrewAI", "PyTorch"],
        soft_skills=["Communication", "Problem Solving"],
        work_experience=["AI Engineer at TechCorp"],
        projects=["SmartHire AI"],
        certifications=["AWS ML Specialty"],
    )
    assert candidate.candidate_name == "Sravya N."
    assert len(candidate.technical_skills) == 3

    # 2. JobRequirements
    job = JobRequirements(
        target_role="Senior AI Engineer",
        required_technical_skills=["Python", "CrewAI", "LangChain"],
        preferred_skills=["Docker", "Kubernetes"],
        qualifications=["Bachelor's degree in CS or equivalent"],
        experience_requirements="3+ years",
        core_responsibilities=["Architect multi-agent pipelines"],
    )
    assert job.target_role == "Senior AI Engineer"

    # 3. SkillMatchReport (with score boundary test 0-100)
    match = SkillMatchReport(
        match_score_percentage=85,
        matching_skills=["Python", "CrewAI"],
        missing_skills=["Kubernetes"],
        partially_matched_skills=["Docker"],
        evidence_and_justification="Candidate possesses strong core skills but lacks container orchestration.",
    )
    assert match.match_score_percentage == 85

    # Test score validation constraint (>100 should fail)
    try:
        SkillMatchReport(
            match_score_percentage=150,
            evidence_and_justification="Invalid",
        )
        assert False, "Should have raised ValidationError for score > 100"
    except ValidationError:
        pass

    # 4. ResumeReviewReport
    review = ResumeReviewReport(
        overall_presentation_score="Strong Candidate",
        identified_weaknesses=["Lacks quantifiable impact in project bullets"],
        actionable_improvements=["Add metrics like percentage improvements"],
        suggested_project_descriptions=["Engineered a multi-agent system reducing evaluation time by 40%"],
    )
    assert len(review.suggested_project_descriptions) == 1

    # 5. CareerAdvisoryPlan
    career = CareerAdvisoryPlan(
        learning_roadmap=["Complete Kubernetes for Developers (2 weeks)"],
        suggested_projects=["Deploy containerized Ollama cluster with KServe"],
        technical_interview_questions=["How do you manage agent context window limits?"],
        hr_behavioral_interview_questions=["Describe a challenging engineering trade-off you made."],
        final_hiring_recommendation="Strong Hire",
    )
    assert career.final_hiring_recommendation == "Strong Hire"

    print("  [PASS] All 5 Pydantic structured output models verified with strict validation.")


if __name__ == "__main__":
    print("Running Phase 6 CrewAI Task Development Tests:")
    test_task_1_parse_resume()
    test_task_2_analyze_job()
    test_task_3_skill_matching_context()
    test_task_4_resume_review_context()
    test_task_5_career_advice_context()
    test_all_tasks_sequence()
    test_pydantic_schemas_validation()
    print("\nAll Phase 6 Task Tests Passed Successfully!")
