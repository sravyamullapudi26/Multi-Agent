"""
Ollama Manager Module
Centralized, reusable local LLM configuration, health checks, model verification,
and connection testing for SmartHire AI. Keeps all LLM logic separate from agents.
"""

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, List, Optional
from dotenv import load_dotenv

# Base project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(dotenv_path=BASE_DIR / ".env")

# Ensure writable local storage directory for CrewAI credentials
local_storage = BASE_DIR / ".localappdata"
local_storage.mkdir(parents=True, exist_ok=True)
try:
    cred_test = Path(os.environ.get("LOCALAPPDATA", "")) / "crewai" / "credentials"
    cred_test.mkdir(parents=True, exist_ok=True)
except Exception:
    os.environ["LOCALAPPDATA"] = str(local_storage)

# Defaults from environment
DEFAULT_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:1b")


@dataclass
class OllamaHealthCheck:
    """Represents the health and availability status of the local Ollama instance."""
    is_online: bool
    configured_model: str
    is_model_available: bool
    available_models: List[str] = field(default_factory=list)
    host_url: str = "http://localhost:11434"
    error_message: Optional[str] = None
    actionable_remedy: Optional[str] = None


@dataclass
class LLMTestResponse:
    """Result of a test completion prompt sent to the local LLM."""
    success: bool
    prompt: str
    response_text: str
    latency_seconds: float
    model_name: str
    error_message: Optional[str] = None


def get_ollama_host_url(base_url: Optional[str] = None) -> str:
    """Extracts root Ollama host URL (e.g., http://localhost:11434) from base URL."""
    url = base_url or os.getenv("OLLAMA_BASE_URL", DEFAULT_BASE_URL)
    url = url.rstrip("/")
    if url.endswith("/v1"):
        url = url[:-3]
    return url


def check_ollama_connection(
    base_url: Optional[str] = None,
    target_model: Optional[str] = None,
    timeout: float = 3.0,
) -> OllamaHealthCheck:
    """
    Checks whether the local Ollama service is running and whether the
    configured model is installed and ready for inference.
    """
    host_url = get_ollama_host_url(base_url)
    model = target_model or os.getenv("OLLAMA_MODEL", DEFAULT_MODEL)

    tags_endpoint = f"{host_url}/api/tags"

    try:
        req = urllib.request.Request(tags_endpoint, headers={"User-Agent": "SmartHireAI-HealthCheck"})
        with urllib.request.urlopen(req, timeout=timeout) as response:
            if response.status != 200:
                return OllamaHealthCheck(
                    is_online=False,
                    configured_model=model,
                    is_model_available=False,
                    host_url=host_url,
                    error_message=f"Ollama server returned HTTP {response.status}",
                    actionable_remedy="Check Ollama logs or restart the service using 'ollama serve'.",
                )
            data = json.loads(response.read().decode("utf-8"))

        # Parse installed models
        models_data = data.get("models", [])
        available_names = [m.get("name", "") for m in models_data]

        # Model matching logic (matches 'llama3.2:1b', 'llama3.2:latest', or prefix)
        model_found = False
        target_norm = model.lower()
        for name in available_names:
            name_norm = name.lower()
            if target_norm == name_norm:
                model_found = True
                break
            if ":" not in target_norm and name_norm.startswith(f"{target_norm}:"):
                model_found = True
                break
            if name_norm.split(":")[0] == target_norm.split(":")[0]:
                model_found = True
                break

        if not model_found:
            return OllamaHealthCheck(
                is_online=True,
                configured_model=model,
                is_model_available=False,
                available_models=available_names,
                host_url=host_url,
                error_message=f"Configured model '{model}' was not found in local Ollama installation.",
                actionable_remedy=f"Run 'ollama pull {model}' in your terminal to download this model, or choose from: {', '.join(available_names) if available_names else 'No models found'}.",
            )

        return OllamaHealthCheck(
            is_online=True,
            configured_model=model,
            is_model_available=True,
            available_models=available_names,
            host_url=host_url,
        )

    except urllib.error.URLError as e:
        return OllamaHealthCheck(
            is_online=False,
            configured_model=model,
            is_model_available=False,
            host_url=host_url,
            error_message=f"Cannot connect to Ollama at {host_url}: {e.reason}",
            actionable_remedy=(
                "Ollama is not running. Please open your terminal and run 'ollama serve' "
                "or launch the Ollama desktop app from your Windows system tray."
            ),
        )
    except Exception as e:
        return OllamaHealthCheck(
            is_online=False,
            configured_model=model,
            is_model_available=False,
            host_url=host_url,
            error_message=f"Unexpected error communicating with Ollama: {str(e)}",
            actionable_remedy="Verify Ollama installation and ensure port 11434 is not blocked.",
        )


def get_crewai_llm(
    model_name: Optional[str] = None,
    base_url: Optional[str] = None,
    temperature: float = 0.2,
) -> Any:
    """
    Creates and returns an initialized CrewAI LLM instance configured
    to use the local Ollama OpenAI-compatible endpoint.
    No OpenAI cloud API keys are used.
    """
    from crewai import LLM

    resolved_model = model_name or os.getenv("OLLAMA_MODEL", DEFAULT_MODEL)
    resolved_base_url = base_url or os.getenv("OLLAMA_BASE_URL", DEFAULT_BASE_URL)

    return LLM(
        model=resolved_model,
        base_url=resolved_base_url,
        api_key="ollama",
        custom_openai=True,
        temperature=temperature,
    )


def test_llm_prompt(
    prompt: str = "Explain what a resume is in one concise, simple sentence.",
    model_name: Optional[str] = None,
    base_url: Optional[str] = None,
    timeout: float = 30.0,
) -> LLMTestResponse:
    """
    Directly tests inference with the local Ollama LLM using its OpenAI-compatible
    chat completions API (/v1/chat/completions) with no cloud credentials.
    """
    resolved_model = model_name or os.getenv("OLLAMA_MODEL", DEFAULT_MODEL)
    resolved_base_url = (base_url or os.getenv("OLLAMA_BASE_URL", DEFAULT_BASE_URL)).rstrip("/")
    if not resolved_base_url.endswith("/v1"):
        resolved_base_url = f"{resolved_base_url}/v1"

    endpoint = f"{resolved_base_url}/chat/completions"

    payload = {
        "model": resolved_model,
        "messages": [
            {
                "role": "user",
                "content": prompt,
            }
        ],
        "temperature": 0.2,
        "stream": False,
    }

    start_time = time.time()
    try:
        data_bytes = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            endpoint,
            data=data_bytes,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer ollama",
                "User-Agent": "SmartHireAI-TestRunner",
            },
            method="POST",
        )

        with urllib.request.urlopen(req, timeout=timeout) as response:
            latency = round(time.time() - start_time, 2)
            if response.status != 200:
                return LLMTestResponse(
                    success=False,
                    prompt=prompt,
                    response_text="",
                    latency_seconds=latency,
                    model_name=resolved_model,
                    error_message=f"HTTP {response.status}: Failed to generate completion.",
                )

            res_json = json.loads(response.read().decode("utf-8"))
            choices = res_json.get("choices", [])
            if not choices:
                return LLMTestResponse(
                    success=False,
                    prompt=prompt,
                    response_text="",
                    latency_seconds=latency,
                    model_name=resolved_model,
                    error_message="Received empty response choices from LLM.",
                )

            reply = choices[0].get("message", {}).get("content", "").strip()
            return LLMTestResponse(
                success=True,
                prompt=prompt,
                response_text=reply,
                latency_seconds=latency,
                model_name=resolved_model,
            )

    except urllib.error.URLError as e:
        latency = round(time.time() - start_time, 2)
        return LLMTestResponse(
            success=False,
            prompt=prompt,
            response_text="",
            latency_seconds=latency,
            model_name=resolved_model,
            error_message=f"Connection error reaching Ollama at {endpoint}: {e.reason}",
        )
    except Exception as e:
        latency = round(time.time() - start_time, 2)
        return LLMTestResponse(
            success=False,
            prompt=prompt,
            response_text="",
            latency_seconds=latency,
            model_name=resolved_model,
            error_message=f"Error executing test prompt: {str(e)}",
        )
