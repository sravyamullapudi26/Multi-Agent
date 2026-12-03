"""
SmartHire AI – Unit Tests for Resume Matching Engine (Phase 8)
Verifies:
1. Skill normalization (casing, synonyms, punctuation, special symbols C++, C#, .NET).
2. Exact matching (100% credit).
3. Partial matching (50% credit).
4. Missing skills detection (0% credit).
5. Weighted scoring formula (Mandatory 70% vs Preferred 30%).
6. Edge cases (0% match, 100% match, only mandatory, only preferred, empty inputs).
7. Anti-hallucination evidence guardrail (unverified skills rejected).
8. Pandas DataFrame matrix generation.
9. Non-ATS disclaimer validation.
"""

import sys
import os
from pathlib import Path
import pandas as pd

# Set up project root path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Ensure writable local storage directory for any potential CrewAI/OS calls
local_storage = PROJECT_ROOT / ".localappdata"
local_storage.mkdir(parents=True, exist_ok=True)
os.environ["LOCALAPPDATA"] = str(local_storage)

from utils.matching_engine import (
    normalize_skill,
    is_skill_evidenced_in_text,
    evaluate_skill_match,
    calculate_weighted_match_score,
    MatchingReport,
    SkillEvaluationItem,
    MATCHING_ENGINE_DISCLAIMER,
)


def test_skill_normalization():
    """Verifies skill normalization across synonyms, abbreviations, and symbols."""
    print("  [1/9] Testing skill normalization...")

    # Programming languages
    assert normalize_skill("py") == "python", f"Failed: 'py' -> {normalize_skill('py')}"
    assert normalize_skill("python3") == "python", "Failed: 'python3'"
    assert normalize_skill("  PYTHON  ") == "python", "Failed: uppercase and whitespace"
    assert normalize_skill("js") == "javascript", "Failed: 'js'"
    assert normalize_skill("ts") == "typescript", "Failed: 'ts'"

    # Special symbol preservation
    assert normalize_skill("c++") == "c++", f"Failed: 'c++' -> {normalize_skill('c++')}"
    assert normalize_skill("cpp") == "c++", "Failed: 'cpp' -> 'c++'"
    assert normalize_skill("c#") == "c#", f"Failed: 'c#' -> {normalize_skill('c#')}"
    assert normalize_skill("csharp") == "c#", "Failed: 'csharp' -> 'c#'"
    assert normalize_skill(".net") == ".net", f"Failed: '.net' -> {normalize_skill('.net')}"
    assert normalize_skill("dotnet") == ".net", "Failed: 'dotnet' -> '.net'"

    # Cloud & DevOps
    assert normalize_skill("k8s") == "kubernetes", "Failed: 'k8s'"
    assert normalize_skill("kube") == "kubernetes", "Failed: 'kube'"
    assert normalize_skill("aws") == "amazon web services", "Failed: 'aws'"
    assert normalize_skill("gcp") == "google cloud platform", "Failed: 'gcp'"
    assert normalize_skill("cicd") == "ci/cd", "Failed: 'cicd'"

    # AI & ML
    assert normalize_skill("ml") == "machine learning", "Failed: 'ml'"
    assert normalize_skill("dl") == "deep learning", "Failed: 'dl'"
    assert normalize_skill("genai") == "generative ai", "Failed: 'genai'"
    assert normalize_skill("llm") == "large language models", "Failed: 'llm'"
    assert normalize_skill("crew-ai") == "crewai", "Failed: 'crew-ai'"

    # Punctuation stripping for unmapped skills
    assert normalize_skill("Django!!") == "django", "Failed to strip exclamation"
    assert normalize_skill("  (FastAPI)  ") == "fastapi", "Failed to strip parentheses"
    assert normalize_skill("") == "", "Failed empty string check"
    assert normalize_skill(None) == "", "Failed None check"
    print("    PASSED: Normalization correctly handles synonyms, aliases, and special characters.")


def test_exact_matches():
    """Verifies that identical or canonical skills receive 100% exact match credit."""
    print("  [2/9] Testing exact match evaluation...")
    candidate_skills = ["Python", "Docker", "PyTorch"]
    mandatory_skills = ["py", "docker", "torch"]

    report = calculate_weighted_match_score(
        candidate_skills=candidate_skills,
        mandatory_skills=mandatory_skills,
        preferred_skills=[],
        mandatory_weight=0.70,
        preferred_weight=0.30,
    )

    assert report.final_score == 100.0, f"Expected 100.0, got {report.final_score}"
    assert report.mandatory_score == 100.0
    assert len(report.exact_matches) == 3
    assert len(report.missing_mandatory_skills) == 0
    print("    PASSED: Exact matching awarded 100% credit across all canonical matches.")


def test_partial_matches():
    """Verifies that adjacent or substring skills receive partial credit (50%)."""
    print("  [3/9] Testing partial match evaluation...")
    candidate_skills = ["fastapi"]
    mandatory_skills = ["api"]

    report = calculate_weighted_match_score(
        candidate_skills=candidate_skills,
        mandatory_skills=mandatory_skills,
        preferred_skills=[],
        partial_credit_ratio=0.50,
    )

    assert len(report.partial_matches) == 1, f"Expected 1 partial match, got {report.partial_matches}"
    assert report.partial_matches[0] == ("api", "fastapi")
    assert report.mandatory_score == 50.0, f"Expected 50.0%, got {report.mandatory_score}%"
    print("    PASSED: Partial matching detected and awarded 50% credit.")


def test_missing_skills():
    """Verifies that absent required skills receive 0% credit and are listed as gaps."""
    print("  [4/9] Testing missing skills identification...")
    candidate_skills = ["Python"]
    mandatory_skills = ["Python", "Kubernetes", "AWS"]

    report = calculate_weighted_match_score(
        candidate_skills=candidate_skills,
        mandatory_skills=mandatory_skills,
        preferred_skills=[],
    )

    assert "Kubernetes" in report.missing_mandatory_skills
    assert "AWS" in report.missing_mandatory_skills
    # 1 out of 3 skills matched = 33.3%
    assert abs(report.mandatory_score - 33.3) < 0.2
    assert report.final_score == report.mandatory_score
    print("    PASSED: Missing skills accurately captured with 0% awarded credit.")


def test_weighted_scoring_formula():
    """Verifies the 70% Mandatory / 30% Preferred transparent weighted formula."""
    print("  [5/9] Testing weighted scoring formula (70/30)...")
    candidate_skills = ["Python", "Machine Learning"]
    mandatory_skills = ["Python", "Machine Learning"]  # 100% mandatory match
    preferred_skills = ["Kubernetes", "AWS"]            # 0% preferred match

    report = calculate_weighted_match_score(
        candidate_skills=candidate_skills,
        mandatory_skills=mandatory_skills,
        preferred_skills=preferred_skills,
        mandatory_weight=0.70,
        preferred_weight=0.30,
    )

    assert report.mandatory_score == 100.0, f"Expected 100.0%, got {report.mandatory_score}%"
    assert report.preferred_score == 0.0, f"Expected 0.0%, got {report.preferred_score}%"
    # 0.70 * 100 + 0.30 * 0 = 70.0%
    assert report.final_score == 70.0, f"Expected 70.0%, got {report.final_score}%"

    # Inverted test: candidate meets preferred but misses mandatory
    inv_candidate = ["Kubernetes", "AWS"]
    inv_report = calculate_weighted_match_score(
        candidate_skills=inv_candidate,
        mandatory_skills=mandatory_skills,
        preferred_skills=preferred_skills,
        mandatory_weight=0.70,
        preferred_weight=0.30,
    )

    assert inv_report.mandatory_score == 0.0
    assert inv_report.preferred_score == 100.0
    # 0.70 * 0 + 0.30 * 100 = 30.0%
    assert inv_report.final_score == 30.0, f"Expected 30.0%, got {inv_report.final_score}%"
    print("    PASSED: Weighted formula calculates mathematically correct 70/30 scores.")


def test_edge_cases():
    """Verifies edge cases: 0% match, mandatory only, preferred only, empty lists."""
    print("  [6/9] Testing edge cases...")

    # 1. Zero percent match
    zero_report = calculate_weighted_match_score(
        candidate_skills=["Java"],
        mandatory_skills=["Python", "Docker"],
        preferred_skills=["Kubernetes"],
    )
    assert zero_report.final_score == 0.0, "Expected 0.0% for disjoint skills"

    # 2. Only Mandatory skills specified (no preferred)
    mand_only_report = calculate_weighted_match_score(
        candidate_skills=["Python"],
        mandatory_skills=["Python", "Docker"],
        preferred_skills=[],
    )
    # Weight normalized to 1.0 for mandatory
    assert mand_only_report.mandatory_weight == 1.0
    assert mand_only_report.preferred_weight == 0.0
    assert mand_only_report.final_score == 50.0

    # 3. Only Preferred skills specified (no mandatory)
    pref_only_report = calculate_weighted_match_score(
        candidate_skills=["Kubernetes"],
        mandatory_skills=[],
        preferred_skills=["Kubernetes", "AWS"],
    )
    assert pref_only_report.mandatory_weight == 0.0
    assert pref_only_report.preferred_weight == 1.0
    assert pref_only_report.final_score == 50.0

    # 4. Empty candidate and job skills
    empty_report = calculate_weighted_match_score(
        candidate_skills=[],
        mandatory_skills=[],
        preferred_skills=[],
    )
    assert empty_report.final_score == 0.0
    print("    PASSED: All boundary edge cases handled gracefully without exceptions.")


def test_anti_hallucination_evidence_check():
    """Verifies that skills lacking textual evidence in the resume are not awarded credit."""
    print("  [7/9] Testing anti-hallucination evidence guardrail...")
    resume_text = "Jane Doe has 3 years of software engineering in Python and Docker."

    # Direct evidence check function
    assert is_skill_evidenced_in_text("Python", resume_text) is True
    assert is_skill_evidenced_in_text("Docker", resume_text) is True
    assert is_skill_evidenced_in_text("Kubernetes", resume_text) is False
    assert is_skill_evidenced_in_text("C++", resume_text) is False

    # Skill evaluation rejecting unevidenced skill
    # Even if candidate_skills has "Kubernetes", because resume_text lacks it, it should NOT match
    eval_item = evaluate_skill_match(
        target_skill="Kubernetes",
        candidate_skills=["Kubernetes"],
        category="Mandatory",
        full_resume_text=resume_text,
    )
    assert eval_item.status == "Missing", f"Expected Missing, got {eval_item.status}"
    assert eval_item.awarded_score == 0.0

    # Skill with evidence matches
    evidenced_item = evaluate_skill_match(
        target_skill="Python",
        candidate_skills=["Python"],
        category="Mandatory",
        full_resume_text=resume_text,
    )
    assert evidenced_item.status == "Exact Match"
    assert evidenced_item.awarded_score == 1.0
    print("    PASSED: Strict evidence validation protects against hallucinated skills.")


def test_pandas_dataframe_output():
    """Verifies that a structured Pandas DataFrame is generated with all expected columns."""
    print("  [8/9] Testing Pandas DataFrame matrix output...")
    report = calculate_weighted_match_score(
        candidate_skills=["Python", "Docker"],
        mandatory_skills=["Python", "Kubernetes"],
        preferred_skills=["Docker", "AWS"],
    )

    df = report.breakdown_df
    assert isinstance(df, pd.DataFrame), "Output breakdown is not a Pandas DataFrame"
    assert not df.empty, "DataFrame should not be empty"

    expected_columns = [
        "Requirement",
        "Normalized",
        "Importance",
        "Status",
        "Matched Candidate Skill",
        "Awarded Credit",
        "Evidence Note",
    ]
    for col in expected_columns:
        assert col in df.columns, f"Missing expected column: '{col}'"

    # 2 mandatory + 2 preferred = 4 rows
    assert len(df) == 4, f"Expected 4 rows in matrix, got {len(df)}"
    print("    PASSED: Pandas DataFrame generated correctly with full schema.")


def test_non_ats_disclaimer():
    """Verifies that the non-ATS disclaimer is explicitly present in the report."""
    print("  [9/9] Testing Non-ATS compliance disclaimer...")
    report = calculate_weighted_match_score(
        candidate_skills=["Python"],
        mandatory_skills=["Python"],
    )

    assert "NOT an official" in report.disclaimer
    assert "Applicant Tracking System (ATS)" in report.disclaimer
    assert report.disclaimer == MATCHING_ENGINE_DISCLAIMER
    print("    PASSED: Non-ATS disclaimer is prominently included.")


def main():
    print("\n" + "=" * 65)
    print(" SmartHire AI – Phase 8 Resume Matching Engine Test Suite")
    print("=" * 65)

    tests = [
        test_skill_normalization,
        test_exact_matches,
        test_partial_matches,
        test_missing_skills,
        test_weighted_scoring_formula,
        test_edge_cases,
        test_anti_hallucination_evidence_check,
        test_pandas_dataframe_output,
        test_non_ats_disclaimer,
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

    print("=" * 65)
    print(f" Summary: {passed}/{len(tests)} tests passed ({failed} failed)")
    print("=" * 65 + "\n")

    if failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
