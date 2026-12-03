"""
Multi-Agent Orchestration & Workflow Integration Tests (Phase 7)
Verifies Crew assembly, sequential process configuration, input validation,
and end-to-end execution across all 5 specialized agents.
"""

import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from crew.resume_crew import build_resume_crew, run_resume_crew, WorkflowExecutionResult
from agents.resume_agents import (
    resume_parser,
    job_analyzer,
    skill_matcher,
    resume_reviewer,
    career_advisor,
)
from tasks.resume_tasks import (
    parse_resume_task,
    analyze_job_task,
    match_skills_task,
    review_resume_task,
    career_advice_task,
)
from utils.ollama_manager import check_ollama_connection
from crewai import Process


SAMPLE_TEST_RESUME = """
Name: Sravya N.
Education: Bachelor of Technology in Computer Science (Artificial Intelligence & Data Science)
Skills: Python, Machine Learning, Deep Learning, NLP, LangChain, CrewAI, Streamlit, Pandas
Experience:
- AI Engineer at CloudScale: Developed multi-agent workflows using CrewAI and Ollama.
Projects:
- SmartHire AI: Built an intelligent resume evaluator integrating local LLMs and Streamlit.
- AI Study Planner: Created automated personalized curriculum generators using NLP.
"""

SAMPLE_TEST_JOB = """
Role: Senior AI / Agentic Systems Engineer
Requirements:
- Strong proficiency in Python, Machine Learning, and Agentic Frameworks (CrewAI, LangChain).
- Experience working with local LLMs (Ollama, Llama 3.2).
- Familiarity with MLOps and containerization (Docker, Kubernetes).
- Good communication and architectural problem-solving skills.
"""


def test_crew_assembly_and_pipeline():
    """Verify Crew configuration, 5 agents, 5 tasks, and sequential execution."""
    crew = build_resume_crew(verbose=False)
    assert crew is not None
    assert len(crew.agents) == 5
    assert len(crew.tasks) == 5
    assert crew.process == Process.sequential

    # Verify exact agent assignments
    expected_agents = [resume_parser, job_analyzer, skill_matcher, resume_reviewer, career_advisor]
    assert crew.agents == expected_agents

    # Verify exact task sequence
    expected_tasks = [parse_resume_task, analyze_job_task, match_skills_task, review_resume_task, career_advice_task]
    assert crew.tasks == expected_tasks

    # Verify context dependencies
    assert match_skills_task.context == [parse_resume_task, analyze_job_task]
    assert review_resume_task.context == [parse_resume_task, match_skills_task]
    assert career_advice_task.context == [parse_resume_task, analyze_job_task, match_skills_task]

    print("  [PASS] test_crew_assembly_and_pipeline: 5 agents, 5 tasks, and sequential context verified.")


def test_crew_input_validation():
    """Verify input validation handles empty strings properly."""
    # Test empty resume
    try:
        run_resume_crew(resume_text="", job_description="Valid JD")
        assert False, "Should have raised ValueError for empty resume text"
    except ValueError as e:
        assert "resume text is empty" in str(e).lower()

    # Test empty job description
    try:
        run_resume_crew(resume_text="Valid resume", job_description="   ")
        assert False, "Should have raised ValueError for empty job description"
    except ValueError as e:
        assert "job description is empty" in str(e).lower()

    print("  [PASS] test_crew_input_validation: Correctly catches empty inputs.")


def test_end_to_end_workflow_execution():
    """Verify the complete multi-agent workflow executes on local Ollama and returns results."""
    health = check_ollama_connection()
    if not health.is_online or not health.is_model_available:
        print("  [SKIP] test_end_to_end_workflow_execution: Local Ollama is offline or model not found.")
        return

    print("\n  [WORKFLOW] Starting live 5-agent sequential execution on local Ollama...")
    result = run_resume_crew(
        resume_text=SAMPLE_TEST_RESUME,
        job_description=SAMPLE_TEST_JOB,
        verbose=True,
    )

    assert isinstance(result, WorkflowExecutionResult)
    if result.success:
        assert len(result.final_output.strip()) > 50
        assert result.execution_time_seconds > 0
        print(f"\n  [PASS] End-to-end workflow completed in {result.execution_time_seconds}s!")
        print(f"         Final synthesis snippet:\n         {result.final_output[:250]}...")
    else:
        print(f"  [FAIL] Workflow failed with error: {result.error_message}")
        assert False, result.error_message


if __name__ == "__main__":
    print("Running Phase 7 Multi-Agent Orchestration Tests:")
    test_crew_assembly_and_pipeline()
    test_crew_input_validation()
    test_end_to_end_workflow_execution()
    print("\nAll Phase 7 Orchestration Unit Tests Passed Successfully!")
