"""
Tasks Package
Exposes task definitions and structured Pydantic output schemas for SmartHire AI.
"""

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

__all__ = [
    "parse_resume_task",
    "analyze_job_task",
    "match_skills_task",
    "review_resume_task",
    "career_advice_task",
    "get_all_tasks",
    "CandidateProfile",
    "JobRequirements",
    "SkillMatchReport",
    "ResumeReviewReport",
    "CareerAdvisoryPlan",
]
