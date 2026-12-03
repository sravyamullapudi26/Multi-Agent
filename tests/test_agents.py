"""
Unit and Independent Agent Tests (Phase 5)
Verifies the configuration, goals, constraints, and independence of all 5 AI agents.
Does NOT assemble the multi-agent Crew yet, keeping each agent independently testable.
"""

import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from agents.resume_agents import (
    resume_parser,
    job_analyzer,
    skill_matcher,
    resume_reviewer,
    career_advisor,
    get_all_agents,
)


def test_agent_1_resume_parser():
    """Verify Resume Parser configuration and anti-hallucination guardrails."""
    agent = resume_parser
    assert agent is not None
    assert agent.role == "Resume Parsing Specialist"
    assert "extract" in agent.goal.lower()
    assert "never invent" in agent.goal.lower() or "never invent" in agent.backstory.lower()
    assert agent.allow_delegation is False
    assert agent.llm is not None
    print("  [PASS] Agent 1: Resume Parser verified.")


def test_agent_2_job_analyzer():
    """Verify Job Description Analyzer configuration."""
    agent = job_analyzer
    assert agent is not None
    assert agent.role == "Job Description Analyst"
    assert "responsibilities" in agent.goal.lower()
    assert "required" in agent.goal.lower()
    assert agent.allow_delegation is False
    assert agent.llm is not None
    print("  [PASS] Agent 2: Job Description Analyzer verified.")


def test_agent_3_skill_matcher():
    """Verify Skill Matching Agent configuration."""
    agent = skill_matcher
    assert agent is not None
    assert agent.role == "Skill Matching Specialist"
    assert "compare" in agent.goal.lower()
    assert "matching" in agent.goal.lower()
    assert "missing" in agent.goal.lower()
    assert agent.allow_delegation is False
    assert agent.llm is not None
    print("  [PASS] Agent 3: Skill Matching Agent verified.")


def test_agent_4_resume_reviewer():
    """Verify Resume Reviewer configuration and constructive feedback focus."""
    agent = resume_reviewer
    assert agent is not None
    assert agent.role == "Resume Review Specialist"
    assert "review" in agent.goal.lower()
    assert "improvements" in agent.goal.lower()
    assert "project descriptions" in agent.goal.lower()
    assert agent.allow_delegation is False
    assert agent.llm is not None
    print("  [PASS] Agent 4: Resume Reviewer verified.")


def test_agent_5_career_advisor():
    """Verify Career Advisor configuration for upskilling and interview prep."""
    agent = career_advisor
    assert agent is not None
    assert agent.role == "Career Development Advisor"
    assert "learning gaps" in agent.goal.lower() or "skills" in agent.goal.lower()
    assert "interview questions" in agent.goal.lower()
    assert agent.allow_delegation is False
    assert agent.llm is not None
    print("  [PASS] Agent 5: Career Advisor verified.")


def test_agent_independence_and_shared_llm():
    """Verify all 5 agents are distinct objects with separate goals and shared local LLM."""
    agents = get_all_agents()
    assert len(agents) == 5

    # Check distinct roles
    roles = [a.role for a in agents]
    assert len(set(roles)) == 5, "Each agent must have a distinct role"

    # Check delegation disabled across all
    for a in agents:
        assert a.allow_delegation is False, f"Delegation should be disabled on {a.role}"
        assert a.llm is not None, f"LLM should be attached to {a.role}"

    print("  [PASS] All 5 agents verified as distinct, independent, non-delegating units.")


if __name__ == "__main__":
    print("Running Phase 5 Individual AI Agent Verification Tests:")
    test_agent_1_resume_parser()
    test_agent_2_job_analyzer()
    test_agent_3_skill_matcher()
    test_agent_4_resume_reviewer()
    test_agent_5_career_advisor()
    test_agent_independence_and_shared_llm()
    print("\nAll Phase 5 Agent Tests Passed Successfully!")
