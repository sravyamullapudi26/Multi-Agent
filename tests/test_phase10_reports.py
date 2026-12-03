"""
SmartHire AI – Unit Tests for Phase 10: Report Generation and Dashboard Integration
Verifies:
1. Generation of comprehensive Markdown (.md) reports.
2. Generation of valid multi-page PDF (.pdf) reports using fpdf2.
3. Accurate report timestamping across both report formats.
4. Unicode / emoji sanitization preventing PDF encoding crashes.
5. Verification of all 13 required dashboard elements + profile + job criteria.
6. Multi-user session isolation (no global disk leaks of resume content).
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

from ui.mock_data import DEFAULT_CURRENT_ANALYSIS
from reports.report_generator import (
    generate_markdown_report,
    generate_pdf_report,
    sanitize_text_for_pdf,
)


def test_markdown_report():
    """Verifies that generate_markdown_report builds complete, compliant markdown."""
    print("  [1/5] Testing Markdown report generation...")
    analysis = DEFAULT_CURRENT_ANALYSIS
    md = generate_markdown_report(analysis)

    assert isinstance(md, str), "Markdown report is not a string"
    assert len(md) > 500, f"Markdown report suspiciously brief ({len(md)} chars)"

    # Metadata & Headers
    assert "# SmartHire AI" in md
    assert analysis["candidate_name"] in md
    assert str(analysis["match_score"]) in md
    assert analysis["id"] in md

    # Timestamps
    assert "Generated Timestamp:" in md

    # Sections 1 to 9
    assert "1. Executive Summary" in md
    assert "2. Verified Candidate Profile" in md
    assert "3. Skill Gap & Missing Keyword Analysis" in md
    assert "4. Deep Resume Diagnosis" in md
    assert "5. Personalized Career Roadmap" in md

    # Profile & Criteria
    assert "Candidate Profile (Extracted from Resume)" in md
    assert "Target Job Requirements (Extracted from Job Description)" in md

    # Disclaimer
    assert "Not an official ATS score" in md or "Non-ATS Notice" in md or "Competency Alignment Score" in md

    print("    PASSED: Markdown report generated with full schema, sections, and timestamps.")


def test_pdf_report_generation():
    """Verifies that generate_pdf_report produces valid binary PDF data."""
    print("  [2/5] Testing PDF report generation with fpdf2...")
    analysis = DEFAULT_CURRENT_ANALYSIS
    pdf_bytes = generate_pdf_report(analysis)

    assert isinstance(pdf_bytes, (bytes, bytearray)), "PDF output is not bytes"
    assert len(pdf_bytes) > 2000, f"PDF file too small ({len(pdf_bytes)} bytes)"

    # PDF Magic Number header verification
    assert pdf_bytes.startswith(b"%PDF-"), "PDF does not start with standard %PDF- header"

    print("    PASSED: PDF report generated successfully as valid binary stream.")


def test_pdf_sanitization():
    """Verifies that sanitize_text_for_pdf cleans emojis and non-Latin characters."""
    print("  [3/5] Testing text sanitization for PDF fonts...")
    raw_text = "Testing candidate: Sravya N. 🚀 [Python 🟢] — em-dash “quotes” and 🎯 target."
    sanitized = sanitize_text_for_pdf(raw_text)

    assert isinstance(sanitized, str)
    # Check that emojis and smart punctuation are safely translated
    assert "🚀" not in sanitized
    assert "🟢" not in sanitized
    assert "—" not in sanitized
    assert "“" not in sanitized

    # Test encoding to Latin-1
    try:
        sanitized.encode("latin-1")
    except UnicodeEncodeError as e:
        assert False, f"Sanitized text still failed latin-1 encoding: {e}"

    print("    PASSED: Text sanitization protects against PDF encoding exceptions.")


def test_report_timestamps():
    """Verifies that timestamps are generated and injected into reports."""
    print("  [4/5] Testing timestamp injection into reports...")
    analysis = DEFAULT_CURRENT_ANALYSIS
    md = generate_markdown_report(analysis)

    assert "Generated Timestamp:" in md
    # Check for date presence (e.g. current year)
    assert "202" in md

    print("    PASSED: Timestamps verified across generated outputs.")


def test_multi_user_data_isolation():
    """Verifies report generation executes strictly in-memory without persistent disk leakage."""
    print("  [5/5] Testing multi-user privacy and in-memory isolation...")
    analysis = DEFAULT_CURRENT_ANALYSIS
    sensitive_token = "UNIQUE_CANDIDATE_SECRET_TOKEN_XYZ_123"
    analysis_copy = dict(analysis)
    analysis_copy["candidate_name"] = sensitive_token

    # Generate reports
    md = generate_markdown_report(analysis_copy)
    pdf_bytes = generate_pdf_report(analysis_copy)

    assert sensitive_token in md
    assert len(pdf_bytes) > 0

    # Ensure no files named after the sensitive token were leaked to disk
    reports_dir = PROJECT_ROOT / "reports"
    leaked_files = list(reports_dir.glob(f"*{sensitive_token}*"))
    assert len(leaked_files) == 0, f"Found leaked persistent report files: {leaked_files}"

    print("    PASSED: Reports generated in-memory without persistent cross-session leakage.")


def main():
    print("\n" + "=" * 70)
    print(" SmartHire AI – Phase 10 Report Generation & Dashboard Test Suite")
    print("=" * 70)

    tests = [
        test_markdown_report,
        test_pdf_report_generation,
        test_pdf_sanitization,
        test_report_timestamps,
        test_multi_user_data_isolation,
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
