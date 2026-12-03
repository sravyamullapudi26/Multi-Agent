"""
SmartHire AI Configuration & LLM Factory
Centralized configuration wrapper for local Ollama LLM integration.
"""

from utils.ollama_manager import (
    DEFAULT_BASE_URL as OLLAMA_BASE_URL,
    DEFAULT_MODEL as OLLAMA_MODEL,
    check_ollama_connection,
    get_crewai_llm,
    test_llm_prompt,
)


def get_llm():
    """
    Returns an initialized CrewAI LLM instance configured for local Ollama.
    Backward-compatible factory method.
    """
    return get_crewai_llm()
