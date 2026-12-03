"""
UI and Mock Data Tests for SmartHire AI (Phase 2)
"""

import sys
from pathlib import Path

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ui.mock_data import (
    DEFAULT_MOCK_HISTORY,
    DEFAULT_CURRENT_ANALYSIS,
    create_mock_analysis_from_input,
)


def test_mock_history_structure():
    assert len(DEFAULT_MOCK_HISTORY) > 0, "Mock history should not be empty"
    for item in DEFAULT_MOCK_HISTORY:
        assert "id" in item
        assert "candidate_name" in item
        assert "match_score" in item
        assert "status" in item
        assert "file_name" in item
        assert isinstance(item["match_score"], (int, float))


def test_current_analysis_structure():
    analysis = DEFAULT_CURRENT_ANALYSIS
    assert "candidate_name" in analysis
    assert "match_score" in analysis
    assert "matching_skills" in analysis
    assert "missing_skills" in analysis
    assert "resume_strengths" in analysis
    assert "improvement_recommendations" in analysis
    assert "career_recommendations" in analysis

    career = analysis["career_recommendations"]
    assert "skills_to_learn" in career
    assert "suggested_projects" in career
    assert "interview_preparation" in career


def test_create_mock_analysis_from_input():
    result = create_mock_analysis_from_input(
        candidate_name="Jane Doe",
        file_name="jane_resume.pdf",
        file_size_bytes=204800,  # 200 KB
        job_description="We need a Python and CrewAI specialist with Machine Learning knowledge.",
    )

    assert result["candidate_name"] == "Jane Doe"
    assert result["file_name"] == "jane_resume.pdf"
    assert result["file_size"] == "200.0 KB"
    assert 60 <= result["match_score"] <= 100
    assert len(result["matching_skills"]) > 0
    assert len(result["missing_skills"]) > 0


if __name__ == "__main__":
    test_mock_history_structure()
    test_current_analysis_structure()
    test_create_mock_analysis_from_input()
    print("All Phase 2 UI unit tests passed successfully!")
