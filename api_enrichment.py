"""Generate a bounded Gemini animal-comedy storyboard and Pixabay source shortlist.

No uploads, paid fallbacks, or secret logging. Pixabay results are research
references only; the current renderer still draws original cartoon characters.
"""
from __future__ import annotations
import json, os, re, sys, urllib.parse, urllib.request
from pathlib import Path

OUT = Path("output")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
ANIMALS = {"cat", "dog", "parrot", "duck", "rabbit", "hamster", "fox", "panda"}

def request_json(url: str, headers: dict[str, str] | None = None, data: dict | None = None) -> dict:
    payload = None if data is None else json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers=headers or {}, method="GET" if payload is None else "POST")
    with urllib.request.urlopen(req, timeout=25) as response:
        return json.loads(response.read().decode("utf-8"))

def gemini_story() -> dict:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not configured")
    prompt = """Create one original, family-friendly animal comedy YouTube Short.
Return ONLY JSON with keys title and scenes. scenes must be 4 objects, each
with animal (choose cat, dog, parrot, duck, rabbit, hamster, fox, panda),
character (short name), and dialogue (one short spoken sentence, <=110 chars).
Use exactly 2 animal characters across the 4 scenes, alternating speakers.
Use a clear setup, escalation and punchline. No copyrighted characters,
existing jokes, unsafe acts, cruelty, dangerous stunts, or claims of real events."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={urllib.parse.quote(key)}"
    result = request_json(url, {"Content-Type": "application/json"}, {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.85, "responseMimeType": "application/json", "maxOutputTokens": 900}
    })
    raw = result["candidates"][0]["content"]["parts"][0]["text"]
    story = json.loads(raw)
    scenes = story.get("scenes")
    if not isinstance(scenes, list) or len(scenes) != 4:
        raise ValueError("Gemini returned an invalid scene count")
    clean = []
    for item in scenes:
        animal = str(item.get("animal", "")).lower()
        character = re.sub(r"[^A-Za-z0-9 _-]", "", str(item.get("character", "Buddy")))[:24].strip()
        dialogue = re.sub(r"\s+", " ", str(item.get("dialogue", ""))).strip()[:110]
        if animal not in ANIMALS or not character or not dialogue:
            raise ValueError("Gemini returned invalid scene fields")
        clean.append({"animal": animal, "character": character, "dialogue": dialogue})
    title = re.sub(r"[^A-Za-z0-9 '!?-]", "", str(story.get("title", "Animal Comedy Short")))[:80].strip()
    return {"title": title or "Animal Comedy Short", "scenes": clean}

def pixabay_references(story: dict) -> list[dict]:
    key = os.getenv("PIXABAY_API_KEY", "").strip()
    if not key:
        raise RuntimeError("PIXABAY_API_KEY is not configured")
    refs, seen = [], set()
    # At most two API lookups: one per unique animal, with per_page=3.
    for animal in dict.fromkeys(s["animal"] for s in story["scenes"]):
        query = urllib.parse.urlencode({"key": key, "q": animal, "per_page": 3, "safesearch": "true"})
        data = request_json("https://pixabay.com/api/videos/?" + query)
        for hit in data.get("hits", [])[:3]:
            page = str(hit.get("pageURL", ""))
            if page and page not in seen:
                seen.add(page)
                refs.append({"animal_query": animal, "page_url": page, "creator": str(hit.get("user", ""))})
    return refs[:8]

def main() -> None:
    OUT.mkdir(exist_ok=True)
    story = gemini_story()
    refs = pixabay_references(story)
    (OUT / "api_story.json").write_text(json.dumps(story, indent=2), encoding="utf-8")
    report = {
        "gemini": {"status": "success", "model": GEMINI_MODEL, "calls": 1},
        "pixabay": {"status": "success", "lookups_max": len(set(s["animal"] for s in story["scenes"])), "references": refs},
        "pixabay_usage_note": "Shortlist only. Current rendered video uses original cartoon artwork, not downloaded Pixabay clips.",
        "cost_guard": "No retries on quota/auth errors; no paid fallback. Provider-side billing must be disabled by the account owner.",
    }
    (OUT / "api_research.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("API storyboard and Pixabay source shortlist prepared. Credentials were not printed.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"API enrichment stopped safely: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
