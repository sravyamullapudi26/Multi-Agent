"""
Independent Single Agent Run Test
Verifies that a single agent can be executed independently on a focused task
without assembling the full Crew workflow.
"""

import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from agents.resume_agents import resume_parser
from utils.ollama_manager import check_ollama_connection
from crewai import Task


def test_single_agent_execution():
    health = check_ollama_connection()
    if not health.is_online:
        print("Ollama is not running. Skipping single agent execution.")
        return

    sample_resume = "Name: Sravya. Education: B.Tech in Computer Science. Skills: Python, Machine Learning."
    task = Task(
        description=f"Extract the candidate name, degree, and top skills from this text:\n{sample_resume}",
        expected_output="A bullet list of Candidate Name, Degree, and Skills.",
        agent=resume_parser,
    )

    print(f"Testing independent execution of agent: '{resume_parser.role}'...")
    result = resume_parser.execute_task(task)
    print("\nAgent Output:")
    print(result)
    assert "Sravya" in str(result)
    print("\nSingle Agent Execution Test Passed Successfully!")


if __name__ == "__main__":
    test_single_agent_execution()
