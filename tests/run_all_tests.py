"""
SmartHire AI - Comprehensive Test Suite Runner
Discovers and executes all unit and integration tests across all modules.
Provides clean diagnostic output, timing metrics, and overall pass/fail status.
"""

import os
import sys
import time
from pathlib import Path

# Set up project root and local cache fallback
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

local_app_data = PROJECT_ROOT / ".localappdata"
local_app_data.mkdir(exist_ok=True)
os.environ["LOCALAPPDATA"] = str(local_app_data)

TEST_MODULES = [
    ("Resume Extraction (PDF & DOCX)", "tests.test_extractor"),
    ("Streamlit UI Navigation & Components", "tests.test_ui"),
    ("Ollama Connection & LLM Config", "tests.test_ollama"),
    ("Specialized AI Agents (5 Agents)", "tests.test_agents"),
    ("CrewAI Tasks & Pydantic Schemas", "tests.test_tasks"),
    ("Multi-Agent Orchestration & Pipeline", "tests.test_crew"),
    ("Weighted Resume Matching Engine", "tests.test_matching_engine"),
    ("AI Analysis & Career Recommendations", "tests.test_phase9_analysis"),
    ("PDF & Markdown Report Generation", "tests.test_phase10_reports"),
]


def run_suite():
    print("=" * 70)
    print("   SMARTHIRE AI - COMPREHENSIVE REGRESSION TEST SUITE RUNNER")
    print("=" * 70)
    print(f"Project Root: {PROJECT_ROOT}")
    print(f"Python Executable: {sys.executable}")
    print("-" * 70)

    total_suites = len(TEST_MODULES)
    suites_passed = 0
    start_time = time.time()

    for idx, (title, module_path) in enumerate(TEST_MODULES, 1):
        print(f"\n[{idx}/{total_suites}] Executing Suite: {title} ({module_path})")
        print("-" * 50)
        try:
            mod = __import__(module_path, fromlist=["*"])
            # Find test functions in the module
            test_funcs = [
                (name, getattr(mod, name))
                for name in dir(mod)
                if name.startswith("test_") and callable(getattr(mod, name))
            ]

            passed_in_mod = 0
            for test_name, test_fn in test_funcs:
                try:
                    test_fn()
                    passed_in_mod += 1
                except Exception as ex:
                    print(f"  [FAIL] {test_name}: {ex}")
                    raise ex

            print(f"--> [PASS] {title}: All {passed_in_mod} test cases passed!")
            suites_passed += 1
        except Exception as e:
            print(f"--> [ERROR] Suite {title} failed: {e}")

    total_duration = time.time() - start_time
    print("\n" + "=" * 70)
    print(f"TEST EXECUTION SUMMARY: {suites_passed}/{total_suites} suites passed in {total_duration:.2f}s")
    if suites_passed == total_suites:
        print("ALL TESTS PASSED SUCCESSFULLY! SYSTEM IS 100% HEALTHY FOR DEPLOYMENT.")
        print("=" * 70)
        return 0
    else:
        print("SOME TESTS FAILED! PLEASE REVIEW LOGS.")
        print("=" * 70)
        return 1


if __name__ == "__main__":
    exit_code = run_suite()
    sys.exit(exit_code)
