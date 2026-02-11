"""
NLP Engine — Hybrid Pipeline with Robust Fallback
1. Try Ollama/Llama 3 for classification + title generation
2. If Ollama fails → fall back to rule-based extraction (spaCy + patterns)
3. spaCy: sentence splitting, NER (owner), POS tagging
4. dateparser: deadline extraction
5. VADER: sentiment analysis
6. Rule-based: urgency detection, priority assignment
"""

import spacy
import re
import dateparser
import logging
from datetime import datetime
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

logger = logging.getLogger(__name__)

nlp = spacy.load("en_core_web_sm")
sentiment_analyzer = SentimentIntensityAnalyzer()

# ── Check Ollama availability at startup ──────────────────────
OLLAMA_AVAILABLE = False
try:
    from app.ollama_engine import (
        classify_sentence as ollama_classify,
        extract_dependency_tasks as ollama_extract_deps,
        check_ollama_status,
    )
    status = check_ollama_status()
    OLLAMA_AVAILABLE = status.get("llama3_available", False)
    if OLLAMA_AVAILABLE:
        logger.info("Ollama + Llama 3 detected — LLM-enhanced mode enabled")
    else:
        logger.warning("Ollama running but Llama 3 not found — using rule-based mode")
except Exception as e:
    logger.warning("Ollama not available (%s) — using rule-based mode", e)


# ── Keyword / pattern lists ───────────────────────────────────
URGENT_KEYWORDS = [
    "asap", "urgent", "immediately", "right now",
    "today", "tomorrow", "critical",
]

TASK_VERBS = {
    "prepare", "send", "review", "complete", "finish", "submit", "deploy",
    "create", "update", "fix", "build", "write", "design", "implement",
    "test", "check", "schedule", "organize", "plan", "assign", "notify",
    "contact", "call", "email", "report", "analyze", "setup", "configure",
    "install", "develop", "draft", "approve", "publish", "upload",
    "download", "migrate", "refactor", "debug", "document", "deliver",
    "present", "train", "coordinate", "investigate", "resolve", "handle",
    "ensure", "verify", "monitor", "launch", "release", "clean", "set",
}

TASK_PATTERNS = [
    r"(?:need|needs)\s+to\s+",
    r"(?:has|have)\s+to\s+",
    r"(?:should|must|shall)\s+",
    r"(?:please|kindly)\s+",
    r"(?:make\s+sure|ensure)\s+",
    r"(?:don'?t\s+forget|remember)\s+to\s+",
    r"(?:assigned\s+to|responsible\s+for)\s+",
]

DECISION_KEYWORDS = [
    "decided", "agreed", "finalized", "approved", "confirmed",
    "we decided", "we agreed", "we finalized", "we approved",
    "decision was", "team decided", "management approved",
    "it was decided", "consensus", "concluded", "resolved to",
    "we will go with", "we chose", "we selected", "we picked",
]

EVENT_KEYWORDS = [
    "meeting", "standup", "call at", "conference",
    "scheduled for", "scheduled on", "scheduled at",
    "workshop", "webinar", "presentation at",
    "demo at", "sync at", "session at",
    "interview", "appointment",
]

STOPWORDS = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by"}

TIME_TOKENS = {
    "tomorrow", "today", "yesterday", "pm", "am",
    "morning", "afternoon", "evening", "night",
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
    "week", "month", "year", "day", "hour", "minute",
    "days", "weeks", "months", "years", "hours", "minutes", "seconds",
    "by", "before", "after", "until",
}

DEPENDENCY_STARTERS = ["after ", "once ", "when "]

# Patterns to skip — signatures, greetings, passive/informational
SKIP_PATTERNS = [
    r"(?i)^(dear|hi|hello|hey|good\s+(morning|afternoon|evening))",
    r"(?i)^(thanks|thank\s+you|regards|sincerely|best|cheers|warm\s+regards)",
    r"(?i)^(mr\.|mrs\.|ms\.|dr\.|prof\.)",
    r"(?i)^(assistant\s+professor|professor|department|orcid|scopus)",
    r"(?i)^https?://",
    r"(?i)^--+$",
]


# ── Helper functions ───────────────────────────────────────────

def normalize_task_title(title: str) -> str:
    """Normalize title for duplicate detection: lowercase → lemmatize → remove stopwords/time words."""
    if not title:
        return ""
    doc = nlp(title.lower())
    tokens = []
    for tok in doc:
        if tok.is_punct or tok.is_space:
            continue
        if tok.text in STOPWORDS or tok.text in TIME_TOKENS:
            continue
        if re.match(r"^\d{1,2}(:\d{2})?(am|pm)?$", tok.text):
            continue
        if re.match(r"^\d{1,2}(st|nd|rd|th)?$", tok.text):
            continue
        tokens.append(tok.lemma_)
    return " ".join(tokens).strip()


def extract_deadline(text: str):
    """Extract deadline from text. Handles explicit dates and relative dates."""
    doc = nlp(text)

    # First: try explicit DATE entities (e.g., "6 February 2026", "Friday")
    for ent in doc.ents:
        if ent.label_ in ("DATE", "TIME"):
            # Try exact parse first (no future preference)
            parsed = dateparser.parse(ent.text)
            if parsed:
                return parsed

    # Second: try dateparser on full text with future preference for relative dates
    deadline = dateparser.parse(text, settings={"PREFER_DATES_FROM": "future"})
    if deadline:
        return deadline
    return None


def detect_sentiment(text: str) -> str:
    score = sentiment_analyzer.polarity_scores(text)["compound"]
    if score >= 0.05:
        return "positive"
    elif score <= -0.05:
        return "negative"
    return "neutral"


def detect_urgency(text: str) -> str:
    low = text.lower()
    for kw in URGENT_KEYWORDS:
        if kw in low:
            return "urgent"
    return "normal"


def extract_owner(text: str) -> str | None:
    """Extract person name via spaCy NER with regex fallback."""
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            parts = ent.text.split()
            if parts:
                return parts[0]

    patterns = [
        r"([A-Z][a-zA-Z]+)\s+(?:will|should|needs?\s+to|has\s+to|must)\s+",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            name = m.group(1)
            skip = {"The", "This", "That", "They", "We", "You", "It",
                    "After", "Once", "When", "Please", "Also", "Then"}
            if name not in skip:
                return name
    return None


def _is_dependency_sentence(text: str) -> bool:
    low = text.lower().strip()
    return any(low.startswith(s) for s in DEPENDENCY_STARTERS)


def _is_passive_voice(sentence: str) -> bool:
    """Detect passive voice (e.g., 'will be shared', 'is scheduled')."""
    doc = nlp(sentence)
    for i, token in enumerate(doc):
        if token.dep_ == "auxpass" or (
            token.dep_ == "nsubjpass"
        ):
            return True
        # Pattern: "be + past participle" (will be shared, is scheduled, was sent)
        if token.lemma_ == "be" and i + 1 < len(doc) and doc[i + 1].tag_ == "VBN":
            return True
    return False


def _is_skip_line(text: str) -> bool:
    """Check if line is a signature, greeting, or non-content."""
    stripped = text.strip()
    if len(stripped) < 3:
        return True
    for pat in SKIP_PATTERNS:
        if re.match(pat, stripped):
            return True
    # Pure URLs or email-like lines
    if stripped.startswith("http") or "@" in stripped and "." in stripped:
        return True
    return False


# ── Rule-based classification (fallback) ──────────────────────

def _rule_based_classify(sentence: str) -> dict:
    """
    Classify a sentence using keyword/pattern matching.
    Returns {"type": "TASK"|"EVENT"|"DECISION"|"INFO", "title": "..."}
    """
    sent_lower = sentence.lower().strip()

    # Skip signatures, greetings, passive/informational
    if _is_skip_line(sentence):
        return {"type": "INFO", "title": ""}

    # Skip passive voice sentences ("will be shared", "is scheduled")
    if _is_passive_voice(sentence):
        # Exception: "scheduled for/on" → EVENT (e.g., "interview is scheduled for Friday")
        if re.search(r'(?i)scheduled\s+(?:for|on|at)', sent_lower):
            title = _extract_clean_title(sentence)
            return {"type": "EVENT", "title": title or sentence.strip()[:80]}
        return {"type": "INFO", "title": ""}

    # Check for DECISION
    for kw in DECISION_KEYWORDS:
        if kw in sent_lower:
            return {"type": "DECISION", "title": sentence.strip()}

    # Check for EVENT
    for kw in EVENT_KEYWORDS:
        if kw in sent_lower:
            title = _extract_clean_title(sentence)
            return {"type": "EVENT", "title": title or sentence.strip()[:80]}

    # Check for TASK using verb patterns  
    for pattern in TASK_PATTERNS:
        if re.search(pattern, sent_lower):
            title = _extract_clean_title(sentence)
            return {"type": "TASK", "title": title or sentence.strip()[:80]}

    # Check for TASK using action verbs (spaCy POS) — only active voice
    doc = nlp(sentence)
    for token in doc:
        if token.pos_ == "VERB" and token.lemma_.lower() in TASK_VERBS:
            # Skip if this verb is in passive construction
            if token.dep_ not in ("auxpass", "agent"):
                title = _extract_clean_title(sentence)
                return {"type": "TASK", "title": title or sentence.strip()[:80]}

    # "will + active verb" pattern (e.g., "John will prepare")
    will_match = re.search(r"(?:will|going\s+to)\s+(\w+)", sent_lower)
    if will_match:
        verb = will_match.group(1)
        if verb not in {"be", "have", "get", "do"} and not _is_passive_voice(sentence):
            title = _extract_clean_title(sentence)
            return {"type": "TASK", "title": title or sentence.strip()[:80]}

    return {"type": "INFO", "title": ""}


def _extract_clean_title(sentence: str) -> str:
    """Extract a clean, concise title from a sentence."""
    cleaned = sentence.strip()

    # Remove greetings / salutations at the start
    cleaned = re.sub(r'^(?:Dear\s+\w+[,.]?\s*)', '', cleaned, flags=re.IGNORECASE).strip()

    # Remove full date/time phrases anywhere
    cleaned = re.sub(
        r'\s*(?:on|for|by|before|until|at)\s+'
        r'(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)'
        r'(?:[,]?\s*\d{1,2}\s+\w+\s+\d{4})?'
        r'(?:\s+\d{1,2}(?::\d{2})?\s*(?:am|pm|AM|PM)?)?',
        '', cleaned, flags=re.IGNORECASE
    ).strip()

    # Remove relative date phrases
    cleaned = re.sub(
        r'\s*(?:by|before|until|on|at)\s+'
        r'(?:tomorrow|today|next\s+\w+)'
        r'(?:\s+\d{1,2}(?::\d{2})?\s*(?:am|pm|AM|PM)?)?',
        '', cleaned, flags=re.IGNORECASE
    ).strip()

    # Remove trailing punctuation
    cleaned = re.sub(r'[.,;!?]+$', '', cleaned).strip()

    # Remove leading filler words
    cleaned = re.sub(
        r'^(?:please|kindly|also|then|and|so|your|the)\s+',
        '', cleaned, flags=re.IGNORECASE
    ).strip()

    # Capitalize first letter
    if cleaned:
        cleaned = cleaned[0].upper() + cleaned[1:]

    # Truncate if too long
    if len(cleaned) > 80:
        cleaned = cleaned[:77] + "..."

    return cleaned


def _rule_based_extract_dependency(sentence: str) -> dict:
    """
    Parse dependency from 'After X, do Y' / 'Once X, Y' / 'When X, Y'.
    Returns {"task_a": "prerequisite", "task_b": "dependent"} or empty.
    """
    patterns = [
        r"(?i)^after\s+(.+?),\s*(.+)$",
        r"(?i)^once\s+(.+?),\s*(.+)$",
        r"(?i)^when\s+(.+?),\s*(.+)$",
    ]
    for pat in patterns:
        m = re.match(pat, sentence.strip())
        if m:
            task_a = _extract_clean_title(m.group(1).strip())
            task_b = _extract_clean_title(m.group(2).strip())
            return {"task_a": task_a, "task_b": task_b}
    return {"task_a": "", "task_b": ""}


# ── Hybrid classify (Ollama → fallback) ───────────────────────

def classify_sentence_hybrid(sentence: str) -> dict:
    """Try Ollama first; if unavailable or returns INFO, try rule-based."""
    global OLLAMA_AVAILABLE

    if OLLAMA_AVAILABLE:
        try:
            result = ollama_classify(sentence)
            # If Ollama returned a real classification, use it
            if result.get("type") and result["type"] != "INFO" and result.get("title"):
                logger.debug("Ollama: '%s...' → %s", sentence[:40], result["type"])
                return result
            # If Ollama returned INFO but with no title, it might have failed silently
            if not result.get("title"):
                # Ollama likely failed (500/timeout) — disable for remaining calls
                logger.info("Ollama returned empty — disabling for this session")
                OLLAMA_AVAILABLE = False
            else:
                # Ollama genuinely said INFO — double-check with rule-based
                fallback = _rule_based_classify(sentence)
                if fallback["type"] != "INFO":
                    return fallback
                return result  # Both agree it's INFO
        except Exception as e:
            logger.warning("Ollama classify error: %s — switching to fallback", e)
            OLLAMA_AVAILABLE = False

    return _rule_based_classify(sentence)


def extract_dependency_hybrid(sentence: str) -> dict:
    """Try Ollama first for dependency extraction; fall back to regex."""
    global OLLAMA_AVAILABLE

    if OLLAMA_AVAILABLE:
        try:
            result = ollama_extract_deps(sentence)
            if result.get("task_a") and result.get("task_b"):
                return result
        except Exception as e:
            logger.warning("Ollama dep extraction error: %s", e)

    return _rule_based_extract_dependency(sentence)


# ── Main extraction pipeline ──────────────────────────────────

def _preprocess_text(text: str) -> str:
    """Clean raw text before NLP: strip signatures, greetings, blank lines."""
    lines = text.split("\n")
    cleaned = []
    in_signature = False

    for line in lines:
        stripped = line.strip()

        # Detect signature block start
        if stripped == "--" or re.match(r'^-{2,}$', stripped):
            in_signature = True
            continue
        if in_signature:
            continue  # Skip everything after "--"

        # Strip common signatures/signoffs
        if re.match(r'(?i)^(thanks|thank\s+you|regards|sincerely|best|cheers|warm\s+regards)', stripped):
            in_signature = True
            continue
        if re.match(r'(?i)^(mr\.|mrs\.|ms\.|dr\.|prof\.)', stripped):
            continue
        if re.match(r'(?i)^(assistant\s+professor|professor|department|orcid|scopus)', stripped):
            continue
        if stripped.startswith("http") or re.match(r'^\S+@\S+\.\S+$', stripped):
            continue

        # Strip greeting prefixes (e.g., "Dear Students," → keep rest only)
        stripped = re.sub(r'^(?:Dear\s+\w+[,.]?\s*)', '', stripped, flags=re.IGNORECASE).strip()
        stripped = re.sub(r'^(?:Hi|Hello|Hey)\s+\w*[,.]?\s*', '', stripped, flags=re.IGNORECASE).strip()

        if stripped:
            cleaned.append(stripped)

    return " ".join(cleaned)

def extract_tasks_and_decisions(text: str):
    """
    Full extraction pipeline:
      1. Preprocess text (strip greetings, signatures, blank lines)
      2. Split into sentences (spaCy)
      3. Classify each sentence (Ollama → rule-based fallback)
      4. For TASK/EVENT: extract structured fields
      5. For DECISION: store directly
      6. For dependency sentences: extract task pair
    Returns (tasks_list, decisions_list)
    """
    cleaned_text = _preprocess_text(text)
    doc = nlp(cleaned_text)
    tasks = []
    decisions = []
    processed_deps = set()

    for sent in doc.sents:
        sent_text = sent.text.strip()
        if not sent_text or len(sent_text) < 5:
            continue

        # ── Handle dependency sentences ──
        if _is_dependency_sentence(sent_text):
            if sent_text in processed_deps:
                continue
            processed_deps.add(sent_text)

            dep_result = extract_dependency_hybrid(sent_text)
            task_a_title = dep_result.get("task_a", "")
            task_b_title = dep_result.get("task_b", "")

            for title, is_prereq in [(task_a_title, True), (task_b_title, False)]:
                if not title:
                    continue

                owner = extract_owner(sent_text)
                deadline = extract_deadline(sent_text)
                sentiment = detect_sentiment(sent_text)
                urgency = detect_urgency(sent_text)
                priority = "high" if urgency == "urgent" or sentiment == "negative" else "medium"
                normalized = normalize_task_title(title)

                entry = {
                    "title": title,
                    "normalized_title": normalized,
                    "description": sent_text,
                    "owner": owner,
                    "deadline": deadline,
                    "priority": priority,
                    "urgency": urgency,
                    "sentiment": sentiment,
                }
                if is_prereq:
                    entry["is_prerequisite"] = True
                else:
                    entry["is_dependent"] = True
                    entry["depends_on_clause"] = dep_result.get("task_a", "")

                tasks.append(entry)
            continue

        # ── Classify sentence (hybrid) ──
        result = classify_sentence_hybrid(sent_text)
        sent_type = result.get("type", "INFO")
        title = result.get("title", "")

        if sent_type == "INFO":
            continue

        if sent_type == "DECISION":
            decisions.append({"decision_text": sent_text})
            continue

        # ── TASK or EVENT — extract structured fields ──
        if not title:
            title = _extract_clean_title(sent_text)
        if not title:
            continue

        owner = extract_owner(sent_text)
        deadline = extract_deadline(sent_text)
        sentiment = detect_sentiment(sent_text)
        urgency = detect_urgency(sent_text)
        priority = "high" if urgency == "urgent" or sentiment == "negative" else "medium"
        normalized = normalize_task_title(title)

        tasks.append({
            "title": title,
            "normalized_title": normalized,
            "description": sent_text,
            "owner": owner,
            "deadline": deadline,
            "priority": priority,
            "urgency": urgency,
            "sentiment": sentiment,
        })

    return tasks, decisions
