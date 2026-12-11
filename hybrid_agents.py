"""Zero-cost local Ollama agent team for animal-comedy Shorts.

All inference is sent to a locally running Ollama server by default.
No cloud endpoint, paid API, or automatic publishing is used.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT_SECONDS", "180"))


class AgentError(RuntimeError):
    """Raised when the local model or an agent response is unavailable."""


def _chat(role: str, instructions: str, payload: dict[str, Any]) -> str:
    """Run one role-specific agent request against local Ollama only."""
    body = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "messages": [
            {
                "role": "system",
                "content": (
                    f"You are the {role} agent in a cautious, zero-budget "
                    "animal-comedy production workflow. Follow the task exactly. "
                    "Do not claim external actions were performed."
                ),
            },
            {
                "role": "user",
                "content": instructions + "\n\nINPUT JSON:\n" +
                           json.dumps(payload, ensure_ascii=False),
            },
        ],
        "options": {"temperature": 0.7},
    }
    request = urllib.request.Request(
        f"{OLLAMA_HOST}/api/chat",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=OLLAMA_TIMEOUT) as response:
            result = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise AgentError(
            f"Local Ollama is unavailable at {OLLAMA_HOST}. Start Ollama, "
            f"pull {OLLAMA_MODEL}, then retry. Details: {exc}"
        ) from exc
    message = result.get("message", {}).get("content", "")
    if not isinstance(message, str) or not message.strip():
        raise AgentError(f"{role} returned an empty response.")
    return message.strip()


def _json_from_text(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start < 0 or end <= start:
        raise AgentError("Agent did not return a JSON object.")
    try:
        value = json.loads(cleaned[start:end + 1])
    except json.JSONDecodeError as exc:
        raise AgentError(f"Agent returned invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise AgentError("Agent response must be a JSON object.")
    return value


def generate_storyboard(niche: str, trends: list[dict[str, str]]) -> dict[str, Any]:
    """Run distinct local roles with explicit hand-offs and validation."""
    trend_input = {"channel_niche": niche, "trend_candidates": trends[:12]}

    concept = _chat(
        "Creative Director",
        "Choose at most one relevant trend, or choose an evergreen idea. "
        "Adapt only broad topic or hook patterns. Never imitate a creator. "
        "Return JSON with keys: title, concept, selected_trend, comedy_payoff, "
        "visual_style. Keep it family-friendly.",
        trend_input,
    )
    concept_data = _json_from_text(concept)

    script = _chat(
        "Animal Dialogue Scriptwriter",
        "Write a 30–45 second original family-friendly animal comedy Short "
        "based on the approved concept. Animals speak in first person; no "
        "narrator. Create 3–5 scenes. Return JSON only with keys title, "
        "description, trend_adaptation, scenes. Each scene must have animal, "
        "character_name, dialogue, visual_query (maximum four words), emotion. "
        "Keep each dialogue under 240 characters. Include setup and payoff. "
        "Do not include subtitles, cruelty, horror, copyrighted catchphrases, "
        "or imitation of existing characters.",
        {"concept": concept_data, "trend_candidates": trends[:12]},
    )
    storyboard = _json_from_text(script)

    review = _chat(
        "Rights and Safety Reviewer",
        "Review the supplied storyboard for copied catchphrases, recognizable "
        "existing characters, imitation, unsafe family content, narrator use, "
        "or missing original setup/payoff. Return JSON only: "
        "{\"passed\": true or false, \"notes\": \"brief reason\"}. "
        "Be conservative; reject uncertain imitation.",
        {"storyboard": storyboard},
    )
    review_data = _json_from_text(review)
    storyboard["originality_review"] = {
        "passed": review_data.get("passed") is True,
        "notes": str(review_data.get("notes", "No review notes supplied"))[:500],
    }
    storyboard["trend_adaptation"] = storyboard.get(
        "trend_adaptation",
        {
            "selected_topic": str(concept_data.get("selected_trend", "")),
            "country": "",
            "transferable_elements": ["broad topic or hook only"],
            "original_angle": str(concept_data.get("concept", ""))[:500],
            "why_relevant": "Selected by the local Creative Director agent",
            "source_url": "",
        },
    )
    storyboard["agent_execution"] = {
        "provider": "Ollama local HTTP API",
        "model": OLLAMA_MODEL,
        "agents": [
            "Creative Director",
            "Animal Dialogue Scriptwriter",
            "Rights and Safety Reviewer",
        ],
        "cloud_inference": False,
    }
    if storyboard["originality_review"]["passed"] is not True:
        raise AgentError("Rights and Safety Reviewer rejected the storyboard.")
    return storyboard


def check_local_ollama() -> dict[str, str]:
    """Check local Ollama availability without generating or spending."""
    request = urllib.request.Request(f"{OLLAMA_HOST}/api/tags", method="GET")
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise AgentError(f"Cannot reach local Ollama: {exc}") from exc
    models = [item.get("name", "") for item in data.get("models", [])]
    if not any(name == OLLAMA_MODEL or name.startswith(OLLAMA_MODEL + ":") for name in models):
        raise AgentError(
            f"Ollama is online but model {OLLAMA_MODEL!r} is not installed. "
            f"Available models: {', '.join(models) or 'none'}"
        )
    return {"host": OLLAMA_HOST, "model": OLLAMA_MODEL, "status": "ready"}


if __name__ == "__main__":
    try:
        print(json.dumps(check_local_ollama(), indent=2))
        preview = generate_storyboard(
            os.getenv("CHANNEL_NICHE", "funny animal conversations"),
            [],
        )
        print(json.dumps(preview, indent=2, ensure_ascii=False))
    except Exception as exc:
        raise SystemExit(f"Local agent preview stopped: {exc}")
