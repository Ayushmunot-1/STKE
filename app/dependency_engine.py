"""
Dependency Engine — uses Ollama (with rule-based fallback) for
dependency task extraction and spaCy normalization for matching.
"""

import re
from app.nlp_engine import normalize_task_title, extract_dependency_hybrid


def detect_dependency(sentence: str):
    """
    Detect dependency pattern (After/Once/When) and extract both tasks.
    Uses Ollama when available, falls back to regex parsing.
    Returns (prerequisite_title, dependent_title, prerequisite_normalized, dependent_normalized)
    or (None, None, None, None) if not a dependency sentence.
    """
    sentence = sentence.strip()
    if not sentence:
        return None, None, None, None

    # Check if sentence matches dependency patterns
    patterns = [
        r"(?i)^after\s+.+,.+",
        r"(?i)^once\s+.+,.+",
        r"(?i)^when\s+.+,.+",
    ]

    is_dep = any(re.match(p, sentence) for p in patterns)
    if not is_dep:
        return None, None, None, None

    # Use hybrid extraction (Ollama → regex fallback)
    result = extract_dependency_hybrid(sentence)
    task_a = result.get("task_a", "").strip()
    task_b = result.get("task_b", "").strip()

    if not task_a or not task_b:
        return None, None, None, None

    norm_a = normalize_task_title(task_a)
    norm_b = normalize_task_title(task_b)

    return task_a, task_b, norm_a, norm_b
