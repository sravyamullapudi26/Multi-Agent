"""
SmartHire AI – Unit Tests for Phase 9: AI Analysis & Career Recommendations
Verifies that all 13 required capabilities are fully implemented, structured, and validated:
1. Resume strengths
2. Resume weaknesses
3. Matching skills
4. Missing skills
5. Partially demonstrated skills
6. Missing keyword analysis
7. Resume improvement recommendations
8. Professional summary improvement suggestions
9. Project description improvement suggestions (Google XYZ formula)
10. Personalized learning roadmap
11. Suggested projects based on skill gaps
12. Technical interview questions
13. HR & Behavioral interview questions
"""

import sys
import os
from pathlib import Path

# Setup project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Ensure writable local storage directory
local_storage = PROJECT_ROOT / ".localappdata"
local_storage.mkdir(parents=True, exist_ok=True)
os.environ["LOCALAPPDATA"] = str(local_storage)

from ui.mock_data import DEFAULT_CURRENT_ANALYSIS, create_mock_analysis_from_input
from utils.matching_engine import extract_missing_keywords, calculate_weighted_match_score
from tasks.resume_tasks import (
    SkillMatchReport,
    ResumeReviewReport,
    CareerAdvisoryPlan,
    match_skills_task,
    review_resume_task,
    career_advice_task,
)
from crew.resume_crew import parse_crew_output_to_analysis_dict, WorkflowExecutionResult


def test_default_analysis_13_items():
    """Verifies all 13 required items are present in the default analysis structure."""
    print("  [1/6] Verifying 13 required items in DEFAULT_CURRENT_ANALYSIS...")
    analysis = DEFAULT_CURRENT_ANALYSIS

    # 1. Resume strengths
    assert "resume_strengths" in analysis and len(analysis["resume_strengths"]) > 0, "Missing item 1: resume_strengths"
    # 2. Resume weaknesses
    assert "resume_weaknesses" in analysis and len(analysis["resume_weaknesses"]) > 0, "Missing item 2: resume_weaknesses"
    # 3. Matching skills
    assert "matching_skills" in analysis and len(analysis["matching_skills"]) > 0, "Missing item 3: matching_skills"
    # 4. Missing skills
    assert "missing_skills" in analysis, "Missing item 4: missing_skills"
    # 5. Partially demonstrated skills
    assert "partial_matches" in analysis, "Missing item 5: partial_matches"
    # 6. Missing keyword analysis
    assert "missing_keywords" in analysis and len(analysis["missing_keywords"]) > 0, "Missing item 6: missing_keywords"
    # 7. Resume improvement recommendations
    assert "improvement_recommendations" in analysis and len(analysis["improvement_recommendations"]) > 0, "Missing item 7: improvement_recommendations"
    # 8. Professional summary improvement suggestions
    assert "professional_summary_suggestions" in analysis and len(analysis["professional_summary_suggestions"]) > 0, "Missing item 8: professional_summary_suggestions"
    # 9. Project description improvement suggestions
    assert "project_description_suggestions" in analysis and len(analysis["project_description_suggestions"]) > 0, "Missing item 9: project_description_suggestions"

    # Career recommendations nested dict
    career = analysis.get("career_recommendations", {})
    # 10. Personalized learning roadmap
    assert "skills_to_learn" in career and len(career["skills_to_learn"]) > 0, "Missing item 10: skills_to_learn"
    # 11. Suggested projects based on skill gaps
    assert "suggested_projects" in career and len(career["suggested_projects"]) > 0, "Missing item 11: suggested_projects"
    # 12. Technical interview questions
    assert "technical_interview_questions" in career and len(career["technical_interview_questions"]) > 0, "Missing item 12: technical_interview_questions"
    # 13. HR interview questions
    assert "hr_interview_questions" in career and len(career["hr_interview_questions"]) > 0, "Missing item 13: hr_interview_questions"

    print("    PASSED: All 13 required analysis and career items exist in DEFAULT_CURRENT_ANALYSIS.")


def test_dynamic_analysis_13_items():
    """Verifies that create_mock_analysis_from_input dynamically builds all 13 items."""
    print("  [2/6] Verifying dynamic generation of all 13 items from input...")
    sample_resume = "Alex has 3 years of experience in Python, PyTorch, Docker, and Pandas."
    sample_jd = "Role: Machine Learning Engineer. Requirements: Python, Docker, Kubernetes, MLflow, CI/CD, AWS."

    result = create_mock_analysis_from_input(
        candidate_name="Alex River",
        file_name="alex_resume.pdf",
        file_size_bytes=102400,
        job_description=sample_jd,
        resume_text=sample_resume,
    )

    # 1-5 Competencies
    assert len(result["resume_strengths"]) > 0, "Missing strengths"
    assert len(result["resume_weaknesses"]) > 0, "Missing weaknesses"
    assert len(result["matching_skills"]) > 0, "Missing matching skills"
    assert "Kubernetes" in result["missing_skills"] or "MLflow" in result["missing_skills"]
    assert "partial_matches" in result

    # 6. Missing keyword analysis
    assert len(result["missing_keywords"]) > 0, "Missing keywords"
    # Kubernetes and AWS are in JD but not resume
    assert "KUBERNETES" in result["missing_keywords"] or "Kubernetes" in result["missing_keywords"]

    # 7-9 Resume enhancements
    assert len(result["improvement_recommendations"]) > 0, "Missing improvements"
    assert len(result["professional_summary_suggestions"]) > 0, "Missing summary suggestions"
    assert len(result["project_description_suggestions"]) > 0, "Missing project suggestions"

    # 10-13 Career roadmap and questions
    career = result["career_recommendations"]
    assert len(career["skills_to_learn"]) > 0, "Missing roadmap"
    assert len(career["suggested_projects"]) > 0, "Missing suggested projects"
    assert len(career["technical_interview_questions"]) > 0, "Missing technical questions"
    assert len(career["hr_interview_questions"]) > 0, "Missing HR questions"

    print("    PASSED: Dynamic analysis synthesizes all 13 items accurately.")


def test_missing_keywords_analyzer():
    """Verifies that extract_missing_keywords accurately detects absent JD terms."""
    print("  [3/6] Verifying missing keyword extraction logic...")
    resume = "Experienced Python developer with expertise in Docker, Pandas, and Streamlit."
    jd = "Seeking a Senior Engineer with Python, Kubernetes, MLOps, CI/CD, and AWS experience."

    missing = extract_missing_keywords(resume, jd)
    # Present in JD but absent in resume
    assert any("KUBERNETES" in k.upper() for k in missing), f"Kubernetes should be missing: {missing}"
    assert any("MLOPS" in k.upper() for k in missing), f"MLOps should be missing: {missing}"
    assert any("AWS" in k.upper() for k in missing), f"AWS should be missing: {missing}"
    # Python and Docker are in resume, so should NOT be in missing
    assert not any(k.upper() == "PYTHON" for k in missing), "Python was in resume, should not be missing"
    assert not any(k.upper() == "DOCKER" for k in missing), "Docker was in resume, should not be missing"
    print("    PASSED: Missing keywords accurately isolated without false positives.")


def test_google_xyz_formula_structure():
    """Verifies project description suggestions adhere to Google XYZ structure."""
    print("  [4/6] Verifying Google XYZ project enhancement formula...")
    analysis = DEFAULT_CURRENT_ANALYSIS
    proj_items = analysis["project_description_suggestions"]

    for item in proj_items:
        assert "project_name" in item
        assert "original_bullet" in item
        assert "improved_bullet" in item
        assert "formula_applied" in item
        # Verify improved bullet is more comprehensive and includes metrics / action
        assert len(item["improved_bullet"]) > len(item["original_bullet"])
        assert "[X]" in item["formula_applied"] and "[Y]" in item["formula_applied"] and "[Z]" in item["formula_applied"]

    print("    PASSED: Google XYZ formula structure verified.")


def test_task_schema_enhancements():
    """Verifies Pydantic task schemas accommodate Phase 9 enhancements."""
    print("  [5/6] Verifying Phase 9 Pydantic schemas...")

    # SkillMatchReport with missing_keywords
    match = SkillMatchReport(
        match_score_percentage=85,
        matching_skills=["Python", "CrewAI"],
        missing_skills=["Kubernetes"],
        partially_matched_skills=["Docker"],
        missing_keywords=["Kubernetes", "MLflow", "CI/CD"],
        evidence_and_justification="Candidate possesses strong core skills.",
    )
    assert len(match.missing_keywords) == 3

    # ResumeReviewReport with strengths and summary
    review = ResumeReviewReport(
        overall_presentation_score="Strong Candidate",
        resume_strengths=["Solid foundation in distributed multi-agent systems"],
        identified_weaknesses=["Lacks quantifiable impact in project bullets"],
        actionable_improvements=["Add metrics like percentage improvements"],
        professional_summary_suggestions=["Results-driven AI engineer with 4+ years of experience..."],
        suggested_project_descriptions=["Engineered a multi-agent system reducing evaluation time by 40%"],
    )
    assert len(review.resume_strengths) == 1
    assert len(review.professional_summary_suggestions) == 1

    print("    PASSED: Pydantic schemas validate all Phase 9 attributes.")


def test_crew_output_parser():
    """Verifies parse_crew_output_to_analysis_dict builds compliant dictionary."""
    print("  [6/6] Verifying CrewAI output parser...")

    # Create mock task outputs simulating agent outputs
    class MockTaskOut:
        def __init__(self, raw_text: str):
            self.raw = raw_text
        def __str__(self):
            return self.raw

    t1 = MockTaskOut("Candidate Name: Sarah Connor\n## Technical Skills\n- Python\n- PyTorch\n- Pandas")
    t2 = MockTaskOut("Target Role: AI Engineer\n## Required Skills\n- Python\n- CrewAI\n- Docker\n## Preferred Skills\n- Kubernetes")
    t3 = MockTaskOut("Match Score: 75%\nMatching Skills: Python\nMissing Skills: Kubernetes")
    t4 = MockTaskOut("## Strengths\n- Strong hands-on Python experience\n## Weaknesses\n- Lacks container orchestration\n## Recommendations\n- Learn Kubernetes")
    t5 = MockTaskOut("## Learning Roadmap\n- Kubernetes in 2 weeks\n## Technical Questions\n- What is an agent?")

    parsed = parse_crew_output_to_analysis_dict(
        tasks_output=[t1, t2, t3, t4, t5],
        final_output=t5.raw,
        resume_text="Sarah Connor has 4 years experience in Python, PyTorch, and Pandas.",
        job_description="Seeking AI Engineer with Python, CrewAI, Docker, Kubernetes.",
        candidate_name="Sarah Connor",
    )

    assert parsed["candidate_name"] == "Sarah Connor"
    assert len(parsed["resume_strengths"]) > 0
    assert len(parsed["resume_weaknesses"]) > 0
    assert len(parsed["matching_skills"]) > 0
    assert len(parsed["missing_keywords"]) > 0
    assert len(parsed["career_recommendations"]["skills_to_learn"]) > 0
    assert len(parsed["career_recommendations"]["suggested_projects"]) > 0
    assert len(parsed["career_recommendations"]["technical_interview_questions"]) > 0
    assert len(parsed["career_recommendations"]["hr_interview_questions"]) > 0

    print("    PASSED: Crew output parser synthesizes all 13 items seamlessly.")


def main():
    print("\n" + "=" * 70)
    print(" SmartHire AI – Phase 9 AI Analysis & Career Recommendations Test Suite")
    print("=" * 70)

    tests = [
        test_default_analysis_13_items,
        test_dynamic_analysis_13_items,
        test_missing_keywords_analyzer,
        test_google_xyz_formula_structure,
        test_task_schema_enhancements,
        test_crew_output_parser,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"    FAILED: {e}")
            failed += 1
        except Exception as e:
            print(f"    ERROR: Unexpected exception: {e}")
            failed += 1

    print("=" * 70)
    print(f" Summary: {passed}/{len(tests)} tests passed ({failed} failed)")
    print("=" * 70 + "\n")

    if failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
