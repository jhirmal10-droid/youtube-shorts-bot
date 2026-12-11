"""Draft-only animal comedy Shorts pipeline.

Creates a vertical video with animal-character dialogue spoken by separate
TTS voices. It does NOT animate mouths or perform visual lip-sync: Pixabay
stock clips are used as the visuals, with each character's speech overlaid.
Nothing is uploaded to YouTube.

External API/TTS calls are disabled unless ALLOW_EXTERNAL_API_CALLS=1.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import edge_tts
import requests
from dotenv import load_dotenv
from google import genai

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
NICHE = os.getenv("CHANNEL_NICHE", "funny animal conversations and unexpected pet reactions")
ALLOW_EXTERNAL_API_CALLS = os.getenv("ALLOW_EXTERNAL_API_CALLS", "0").lower() in {"1", "true", "yes"}
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "output"))
WORK_DIR = OUTPUT_DIR / "work"
FINAL_VIDEO = OUTPUT_DIR / "animal_comedy_draft.mp4"
REPORT_FILE = OUTPUT_DIR / "draft_report.json"

# Separate, free Edge TTS voices. Availability can vary by region/service.
VOICE_BY_CHARACTER = {
    "dog": "en-US-GuyNeural",
    "cat": "en-US-JennyNeural",
    "parrot": "en-US-AriaNeural",
    "monkey": "en-US-DavisNeural",
    "duck": "en-US-TonyNeural",
    "rabbit": "en-GB-SoniaNeural",
    "default": "en-US-AnaNeural",
}


def require_tools() -> None:
    if not ALLOW_EXTERNAL_API_CALLS:
        raise RuntimeError(
            "External calls are disabled. Set ALLOW_EXTERNAL_API_CALLS=1 only "
            "after confirming the Gemini/Pixabay quotas and Edge TTS usage are acceptable."
        )
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is missing.")
    if not PIXABAY_API_KEY:
        raise RuntimeError("PIXABAY_API_KEY is missing.")
    for executable in ("ffmpeg", "ffprobe"):
        if shutil.which(executable) is None:
            raise RuntimeError(f"Required executable not found: {executable}")


def run(command: list[str]) -> None:
    subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def safe_slug(value: str, fallback: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")
    return slug[:40] or fallback


def generate_storyboard_legacy(niche: str) -> dict[str, Any]:
    """Ask Gemini for a short scene-by-scene animal dialogue script."""
    client = genai.Client(api_key=GEMINI_API_KEY)
    prompt = f"""
Create one original, family-friendly, funny 30–45 second YouTube Short about: {niche}

Requirements:
- 3 to 5 scenes, each featuring one clearly identified animal character.
- The animals speak directly in first person using short, natural human dialogue.
- No narrator, no voiceover narrator, no subtitles, no horror, no cruelty.
- Each line should be punchy and easy to speak aloud.
- Give each animal a distinct personality and a visual search query (1–3 simple words).
- The joke should have a setup and a clear payoff.
- Return ONLY valid JSON matching this schema:
{{
  "title": "short catchy title under 60 characters",
  "description": "two-sentence description with relevant hashtags",
  "scenes": [
    {{
      "animal": "dog",
      "character_name": "Biscuit",
      "dialogue": "I heard you say walk. I am already at the door.",
      "visual_query": "funny dog",
      "emotion": "excited"
    }}
  ]
}}
"""
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config={"response_mime_type": "application/json"},
    )
    data = json.loads(response.text or "{}")
    validate_storyboard(data)
    return data


def validate_storyboard(data: dict[str, Any]) -> None:
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not 3 <= len(scenes) <= 5:
        raise ValueError("Storyboard must contain 3 to 5 scenes.")
    for index, scene in enumerate(scenes):
        for key in ("animal", "character_name", "dialogue", "visual_query"):
            if not isinstance(scene.get(key), str) or not scene[key].strip():
                raise ValueError(f"Scene {index + 1} is missing {key}.")
        if len(scene["dialogue"]) > 240:
            raise ValueError(f"Scene {index + 1} dialogue is too long.")
        if len(scene["visual_query"].split()) > 4:
            raise ValueError(f"Scene {index + 1} visual_query must be short.")


def fetch_pixabay_clip(query: str, destination: Path) -> dict[str, str]:
    response = requests.get(
        "https://pixabay.com/api/videos/",
        params={
            "key": PIXABAY_API_KEY,
            "q": query,
            "orientation": "vertical",
            "per_page": 10,
            "safesearch": "true",
        },
        timeout=30,
    )
    response.raise_for_status()
    hits = response.json().get("hits", [])
    if not hits:
        raise RuntimeError(f"No Pixabay video results for query: {query}")

    # Prefer a clip with a vertical format where possible.
    hit = next(
        (item for item in hits if item.get("videos", {}).get("medium", {}).get("url")),
        hits[0],
    )
    videos = hit.get("videos", {})
    video_url = (
        videos.get("medium", {}).get("url")
        or videos.get("large", {}).get("url")
        or videos.get("small", {}).get("url")
    )
    if not video_url:
        raise RuntimeError(f"Pixabay returned no usable video URL for: {query}")

    with requests.get(video_url, stream=True, timeout=60) as download:
        download.raise_for_status()
        with destination.open("wb") as output:
            for chunk in download.iter_content(chunk_size=1024 * 256):
                if chunk:
                    output.write(chunk)

    return {
        "source": "Pixabay",
        "page_url": hit.get("pageURL", ""),
        "creator": hit.get("user", ""),
        "query": query,
    }


async def create_speech(text: str, voice: str, destination: Path) -> None:
    communicator = edge_tts.Communicate(text=text, voice=voice, rate="+4%", volume="+0%")
    await communicator.save(str(destination))


def get_duration(path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        check=True, capture_output=True, text=True,
    )
    return max(1.0, float(result.stdout.strip()))


def render_scene(video: Path, speech: Path, output: Path, duration: float) -> None:
    # The animal stock video is visual footage only. Speech is overlaid as audio;
    # this is not AI mouth animation or frame-accurate lip-sync.
    run([
        "ffmpeg", "-y",
        "-stream_loop", "-1", "-i", str(video),
        "-i", str(speech),
        "-t", f"{duration:.2f}",
        "-vf", (
            "scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,fps=30,setsar=1"
        ),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(output),
    ])


def concatenate_scenes(scene_files: list[Path], output: Path) -> None:
    concat_file = WORK_DIR / "concat.txt"
    with concat_file.open("w", encoding="utf-8") as file:
        for path in scene_files:
            escaped = str(path.resolve()).replace("'", "'\\''")
            file.write(f"file '{escaped}'\n")
    run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-c:a", "aac", "-b:a", "160k", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", str(output),
    ])


# Coordinated workflow agents. Trend discovery uses Google's public RSS feed;
# it does not claim to measure YouTube view counts or channel analytics.
import xml.etree.ElementTree as ET

TREND_FEEDS = {
    "US": "https://trends.google.com/trending/rss?geo=US",
    "AE": "https://trends.google.com/trending/rss?geo=AE",
}
TREND_COUNTRIES = [
    c.strip().upper() for c in os.getenv("TREND_COUNTRIES", "US,AE").split(",")
    if c.strip().upper() in TREND_FEEDS
]


def trend_scout_agent() -> list[dict[str, str]]:
    candidates: list[dict[str, str]] = []
    for country in TREND_COUNTRIES:
        try:
            response = requests.get(TREND_FEEDS[country], timeout=20,
                                    headers={"User-Agent": "AnimalComedyStudio/1.0"})
            response.raise_for_status()
            root = ET.fromstring(response.content)
            for item in root.findall(".//item")[:25]:
                topic = (item.findtext("title") or "").strip()
                if topic:
                    candidates.append({
                        "topic": topic[:180],
                        "country": country,
                        "source_url": (item.findtext("link") or "").strip(),
                        "source": "Google Trends Trending Searches RSS",
                    })
        except (requests.RequestException, ET.ParseError) as exc:
            print(f"Trend Scout: {country} feed unavailable: {exc}", file=sys.stderr)
    unique: list[dict[str, str]] = []
    seen: set[str] = set()
    for item in candidates:
        key = re.sub(r"\\W+", "", item["topic"].lower())
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique[:30]


def trend_analyst_agent(candidates: list[dict[str, str]]) -> list[dict[str, str]]:
    terms = ("animal", "pet", "dog", "cat", "bird", "wildlife", "food", "sports",
             "music", "movie", "game", "weather", "holiday", "technology")
    ranked = []
    for item in candidates:
        score = sum(2 for term in terms if term in item["topic"].lower())
        ranked.append((score, item))
    ranked.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in ranked[:12]]


def creative_team_agent(niche: str, trends: list[dict[str, str]]) -> dict[str, Any]:
    # One Gemini request coordinates the creative roles to reduce API usage.
    client = genai.Client(api_key=GEMINI_API_KEY)
    prompt = f"""
Act as a coordinated team: Trend Analyst, Creative Director, Scriptwriter,
and Rights & Safety Editor.
Channel niche: {niche}
Current Google Trends RSS candidates (not YouTube view rankings):
{json.dumps(trends, ensure_ascii=False)}

Select at most ONE relevant trend. Adapt only broad transferable elements
(topic, hook structure, contrast, pacing, or audience curiosity). Do NOT copy
any article, creator, video, script, catchphrase, character, thumbnail, or
distinctive presentation. Create a genuinely original animal-comedy idea.
If no trend fits, use an evergreen animal idea and report no trend selected.

Create 3–5 scenes for a 30–45 second family-friendly Short. Animals speak
themselves in first-person human dialogue; no narrator, subtitles, cruelty,
or horror. Give each animal a short Pixabay visual query and distinct voice
personality. Include a setup and payoff. Return JSON only:
{{
 "title":"original title under 60 characters",
 "description":"two-sentence description with hashtags",
 "trend_adaptation":{{"selected_topic":"","country":"","transferable_elements":[],
 "original_angle":"","why_relevant":"","source_url":""}},
 "originality_review":{{"passed":true,"notes":"original wording; no imitation"}},
 "scenes":[{{"animal":"dog","character_name":"Biscuit",
 "dialogue":"short original dialogue","visual_query":"funny dog","emotion":"excited"}}]
}}
"""
    response = client.models.generate_content(
        model=GEMINI_MODEL, contents=prompt,
        config={"response_mime_type": "application/json"},
    )
    data = json.loads(response.text or "{}")
    validate_storyboard(data)
    if data.get("originality_review", {}).get("passed") is not True:
        raise ValueError("Rights & Safety Editor rejected this concept.")
    return data


def quality_assurance_agent(video_path: Path, storyboard: dict[str, Any]) -> dict[str, Any]:
    if not video_path.exists() or video_path.stat().st_size < 50_000:
        raise RuntimeError("QA failed: output video missing or too small.")
    duration = get_duration(video_path)
    if not 15 <= duration <= 60:
        raise RuntimeError(f"QA failed: duration {duration:.1f}s is outside 15–60s.")
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "json", str(video_path)],
        check=True, capture_output=True, text=True,
    )
    stream = json.loads(probe.stdout)["streams"][0]
    if (stream.get("width"), stream.get("height")) != (1080, 1920):
        raise RuntimeError("QA failed: expected 1080x1920 video.")
    return {"passed": True, "duration_seconds": round(duration, 2),
            "resolution": "1080x1920", "scene_count": len(storyboard["scenes"]),
            "manual_review_required": True}


def run_agent_team(niche: str) -> tuple[dict[str, Any], list[dict[str, str]]]:
    print("[Agent 1/7] Trend Scout: fetching latest public search trends...")
    raw = trend_scout_agent()
    print(f"[Agent 2/7] Trend Analyst: ranking {len(raw)} topics...")
    shortlist = trend_analyst_agent(raw)
    print("[Agents 3–5/7] Creative Director, Scriptwriter, Rights & Safety Editor...")
    story = creative_team_agent(niche, shortlist)
    return story, raw


def build_draft() -> dict[str, Any]:
    require_tools()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if WORK_DIR.exists():
        shutil.rmtree(WORK_DIR)
    WORK_DIR.mkdir(parents=True)

    storyboard, trend_candidates = run_agent_team(NICHE)
    rendered: list[Path] = []
    sources: list[dict[str, str]] = []
    scene_report: list[dict[str, str]] = []

    for index, scene in enumerate(storyboard["scenes"], start=1):
        animal = safe_slug(scene["animal"], "animal")
        scene_dir = WORK_DIR / f"scene_{index:02d}"
        scene_dir.mkdir()
        clip_path = scene_dir / "visual.mp4"
        speech_path = scene_dir / "dialogue.mp3"
        segment_path = scene_dir / "segment.mp4"

        source = fetch_pixabay_clip(scene["visual_query"], clip_path)
        voice = VOICE_BY_CHARACTER.get(animal, VOICE_BY_CHARACTER["default"])
        asyncio.run(create_speech(scene["dialogue"], voice, speech_path))
        duration = min(9.0, max(3.5, get_duration(speech_path) + 0.6))
        render_scene(clip_path, speech_path, segment_path, duration)

        rendered.append(segment_path)
        sources.append(source)
        scene_report.append({
            "animal": scene["animal"],
            "character_name": scene["character_name"],
            "dialogue": scene["dialogue"],
            "emotion": scene.get("emotion", ""),
            "voice": voice,
            "visual_query": scene["visual_query"],
        })

    concatenate_scenes(rendered, FINAL_VIDEO)
    print("[Agent 7/7] Quality Assurance: checking rendered video...")
    qa_report = quality_assurance_agent(FINAL_VIDEO, storyboard)
    report = {
        "status": "DRAFT_ONLY_NOT_UPLOADED",
        "title": storyboard.get("title", "Funny Animal Moments #Shorts"),
        "description": storyboard.get("description", ""),
        "video_file": str(FINAL_VIDEO),
        "duration_seconds": round(get_duration(FINAL_VIDEO), 2),
        "format": "1080x1920 vertical, 30 fps",
        "audio": "Separate character TTS dialogue; no narrator",
        "lip_sync": "NOT_IMPLEMENTED: stock footage mouths are not animated or synchronized",
        "agent_team": [\n            "Trend Scout", "Trend Analyst", "Creative Director",\n            "Scriptwriter", "Rights & Safety Editor", "Production Manager",\n            "Quality Assurance",\n        ],\n        "trend_source": "Google Trends Trending Searches RSS (not YouTube-specific trend analytics)",\n        "trend_candidates": trend_candidates,\n        "trend_adaptation": storyboard.get("trend_adaptation", {}),\n        "originality_review": storyboard.get("originality_review", {}),\n        "quality_assurance": qa_report,\n        "scenes": scene_report,
        "pixabay_sources": sources,
        "publication": "Manual review and approval required; this pipeline never uploads.",
    }
    REPORT_FILE.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


if __name__ == "__main__":
    try:
        result = build_draft()
        print(json.dumps(result, indent=2, ensure_ascii=False))
        print(f"Draft video: {FINAL_VIDEO}")
        print(f"Review report: {REPORT_FILE}")
    except Exception as error:
        print(f"Pipeline stopped: {error}", file=sys.stderr)
        raise


