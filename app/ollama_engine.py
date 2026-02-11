"""
Ollama Engine — Llama 3 integration via local Ollama server.

Provides two core functions:
  1. classify_sentence(text) → {"type": "TASK"|"EVENT"|"DECISION"|"INFO", "title": "..."}
  2. extract_dependency_tasks(text) → {"task_a": "...", "task_b": "..."}
"""

import requests
import json
import re
import logging

logger = logging.getLogger(__name__)

OLLAMA_BASE_URL = "http://localhost:11434"
MODEL_NAME = "llama3:latest"
TIMEOUT = 30  # seconds — fast fallback if Ollama is slow


def _call_ollama(prompt: str, temperature: float = 0.1) -> str:
    """Send a prompt to local Ollama and return the raw text response."""
    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": 256,
                }
            },
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
        return data.get("response", "").strip()
    except requests.exceptions.ConnectionError:
        logger.warning("Ollama server not reachable at %s", OLLAMA_BASE_URL)
        return ""
    except requests.exceptions.Timeout:
        logger.warning("Ollama request timed out after %ds", TIMEOUT)
        return ""
    except Exception as e:
        logger.error("Ollama error: %s", e)
        return ""


def _parse_json_response(raw: str) -> dict:
    """Extract the first JSON object from the LLM response text."""
    if not raw:
        return {}

    # Try direct parse first
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass

    # Find JSON block in markdown fences
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, re.DOTALL)
    if fence_match:
        try:
            return json.loads(fence_match.group(1))
        except json.JSONDecodeError:
            pass

    # Find first { ... } in response
    brace_match = re.search(r"\{[^{}]*\}", raw, re.DOTALL)
    if brace_match:
        try:
            return json.loads(brace_match.group(0))
        except json.JSONDecodeError:
            pass

    return {}


# ── Public API ─────────────────────────────────────────────────


def classify_sentence(sentence: str) -> dict:
    """
    Classify a sentence into one of: TASK, EVENT, DECISION, INFO.
    Also generate a concise task/event title.

    Returns:
        {"type": "TASK"|"EVENT"|"DECISION"|"INFO", "title": "Clean title here"}
    """
    prompt = f"""You are an NLP assistant that classifies sentences from emails, meeting notes, and chat messages.

Classify the following sentence into exactly one category:
- TASK: An action item someone needs to do (e.g., "Complete the report by Friday")
- EVENT: A scheduled meeting or event (e.g., "Team standup at 10 AM")
- DECISION: A decision that was made (e.g., "We decided to use React for the frontend")
- INFO: General information, not actionable (e.g., "The project started last month")

Also generate a short, clean title (3-8 words) that summarizes the action or topic.

Sentence: "{sentence}"

Respond with ONLY a JSON object, no other text:
{{"type": "<TASK|EVENT|DECISION|INFO>", "title": "<short clean title>"}}"""

    raw = _call_ollama(prompt)
    result = _parse_json_response(raw)

    # Validate and normalize
    valid_types = {"TASK", "EVENT", "DECISION", "INFO"}
    sent_type = result.get("type", "INFO").upper().strip()
    if sent_type not in valid_types:
        sent_type = "INFO"

    title = result.get("title", "").strip().strip('"').strip("'")

    return {"type": sent_type, "title": title}


def extract_dependency_tasks(sentence: str) -> dict:
    """
    Given a dependency sentence (After X, do Y / Once X, then Y / When X, Y),
    extract the two task descriptions.

    Returns:
        {"task_a": "prerequisite task", "task_b": "dependent task"}
    """
    prompt = f"""You are an NLP assistant. The following sentence describes a dependency between two tasks.
Extract the two tasks:
- task_a: the prerequisite task (must be done first)
- task_b: the dependent task (done after task_a)

Sentence: "{sentence}"

Respond with ONLY a JSON object, no other text:
{{"task_a": "<prerequisite task title>", "task_b": "<dependent task title>"}}"""

    raw = _call_ollama(prompt)
    result = _parse_json_response(raw)

    task_a = result.get("task_a", "").strip().strip('"').strip("'")
    task_b = result.get("task_b", "").strip().strip('"').strip("'")

    return {"task_a": task_a, "task_b": task_b}


def check_ollama_status() -> dict:
    """Check if Ollama is running and Llama 3 is available."""
    try:
        resp = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        resp.raise_for_status()
        models = resp.json().get("models", [])
        model_names = [m.get("name", "") for m in models]
        has_llama3 = any("llama3" in n for n in model_names)
        return {
            "ollama_running": True,
            "llama3_available": has_llama3,
            "models": model_names,
        }
    except Exception as e:
        return {
            "ollama_running": False,
            "llama3_available": False,
            "error": str(e),
        }
