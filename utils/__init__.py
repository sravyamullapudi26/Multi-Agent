"""
Utils Package
Contains resume document extractors, Ollama configuration, and report formatting utilities.
"""

from utils.resume_extractor import (
    extract_resume_document,
    extract_resume_text,
    ExtractionResult,
)
from utils.ollama_manager import (
    check_ollama_connection,
    get_crewai_llm,
    test_llm_prompt,
    OllamaHealthCheck,
    LLMTestResponse,
)
from utils.matching_engine import (
    normalize_skill,
    is_skill_evidenced_in_text,
    evaluate_skill_match,
    calculate_weighted_match_score,
    extract_missing_keywords,
    MatchingReport,
    SkillEvaluationItem,
    MATCHING_ENGINE_DISCLAIMER,
    CANONICAL_SKILL_MAP,
)

__all__ = [
    "extract_resume_document",
    "extract_resume_text",
    "ExtractionResult",
    "check_ollama_connection",
    "get_crewai_llm",
    "test_llm_prompt",
    "OllamaHealthCheck",
    "LLMTestResponse",
    "normalize_skill",
    "is_skill_evidenced_in_text",
    "evaluate_skill_match",
    "calculate_weighted_match_score",
    "extract_missing_keywords",
    "MatchingReport",
    "SkillEvaluationItem",
    "MATCHING_ENGINE_DISCLAIMER",
    "CANONICAL_SKILL_MAP",
]
