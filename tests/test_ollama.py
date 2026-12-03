"""
Unit and Integration Tests for Ollama Integration (Phase 4)
Verifies local LLM connectivity, model availability, error messaging, and prompt inference.
"""

import os
import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.ollama_manager import (
    check_ollama_connection,
    get_crewai_llm,
    test_llm_prompt,
    OllamaHealthCheck,
    LLMTestResponse,
)


def test_ollama_health_check_structure():
    """Verify health check returns structured and valid OllamaHealthCheck object."""
    health = check_ollama_connection()
    assert isinstance(health, OllamaHealthCheck)
    assert health.host_url.startswith("http://")
    assert bool(health.configured_model) is True
    print(f"  [PASS] test_ollama_health_check_structure: configured_model='{health.configured_model}'")


def test_error_messaging_on_unreachable_port():
    """Verify understandable error and remedy are returned when host is unreachable."""
    bad_health = check_ollama_connection(base_url="http://localhost:59999/v1", timeout=0.8)
    assert bad_health.is_online is False
    assert bad_health.is_model_available is False
    assert bad_health.error_message is not None
    assert bad_health.actionable_remedy is not None
    assert "ollama serve" in bad_health.actionable_remedy
    print("  [PASS] test_error_messaging_on_unreachable_port")


def test_missing_model_detection():
    """Verify non-existent model is detected with clear remedy."""
    health = check_ollama_connection(target_model="non_existent_fake_model_xyz:99b")
    if health.is_online:
        assert health.is_model_available is False
        assert "not found" in health.error_message.lower()
        assert "ollama pull" in health.actionable_remedy
        print(f"  [PASS] test_missing_model_detection (Ollama online, successfully detected missing model)")
    else:
        print(f"  [SKIP] test_missing_model_detection (Ollama is currently offline on sandbox network)")


def test_crewai_llm_configuration():
    """Verify CrewAI LLM is instantiated without OpenAI cloud API dependencies."""
    llm = get_crewai_llm(model_name="llama3.2:1b", temperature=0.2)
    assert llm is not None
    assert "llama3.2" in str(llm.model)
    assert llm.api_key == "ollama"
    assert llm.temperature == 0.2
    print("  [PASS] test_crewai_llm_configuration")


def test_llm_inference_prompt():
    """Verify that local LLM executes a test prompt and returns a meaningful response."""
    health = check_ollama_connection()
    if not health.is_online:
        print("  [SKIP] test_llm_inference_prompt: Ollama service is not reachable from current environment.")
        return

    test_prompt = "Explain what a resume is in one concise sentence."
    print(f"\n  [INFERENCE] Sending test prompt to model '{health.configured_model}'...")
    response = test_llm_prompt(prompt=test_prompt)

    assert isinstance(response, LLMTestResponse)
    if response.success:
        assert len(response.response_text.strip()) > 10
        assert response.latency_seconds > 0
        print(f"  [PASS] test_llm_inference_prompt: Successfully received LLM response in {response.latency_seconds}s:")
        print(f"         Prompt:   \"{test_prompt}\"")
        print(f"         Response: \"{response.response_text}\"")
    else:
        print(f"  [FAIL] test_llm_inference_prompt: {response.error_message}")
        assert False, response.error_message


if __name__ == "__main__":
    print("Running Phase 4 Ollama Integration Tests:")
    test_ollama_health_check_structure()
    test_error_messaging_on_unreachable_port()
    test_missing_model_detection()
    test_crewai_llm_configuration()
    test_llm_inference_prompt()
    print("\nAll Phase 4 Ollama Unit Tests Passed Successfully!")
