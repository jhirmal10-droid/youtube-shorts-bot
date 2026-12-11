import os
import json
import asyncio
import subprocess
import requests
import re
import edge_tts
from dotenv import load_dotenv
from google import genai
from faster_whisper import WhisperModel
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
PIXABAY_API_KEY = os.getenv("PIXABY_API_KEY")
NICHE = os.getenv("CHANNEL_NICHE", "funny real-life animal moments, hilarious pet behavior, and unexpected wildlife comedy")
VOICE = "en-US-ChristopherNeural"

def generate_script(niche: str) -> dict:
    client = genai.Client(api_key=GEMINI_API_KEY)
    prompt = f"""
    Write a hilarious, lighthearted 45-second YouTube Short script about: {niche}.
    Start with a 3-second comedic hook about real animal behavior. Keep sentences punchy, upbeat, and funny—no horror, creepiness, or dark themes.
    For visual_queries, output simple, literal 1-to-2-word stock video terms that exist on Pixabay (such as "funny dog", "cat playing", "cute puppy", "duck walking", "monkey").
    Return ONLY valid JSON with this exact schema:
    {{
        "title": "Catchy funny animal title under 60 chars #Shorts",
        "description": "2-sentence fun description with animal hashtags",
        "narration": "Full spoken voiceover text only, no stage directions",
        "visual_queries": ["search term 1", "search term 2", "search term 3", "search term 4", "search term 5"]
    }}
    """
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={"response_mime_type": "application/json"}
    )
    return json.loads(response.text)

async def generate_voice(text: str, output_wav: str):
    clean_text = re.sub(r'[*#_`~\[\]()]', '', text)
    clean_text = clean_text.replace("—", ", ").replace("–", ", ")
    clean_text = re.sub(r'\s+', ' ', clean_text).strip()

    communicate = edge_tts.Communicate(clean_text, VOICE, rate="+0%")
    await communicate.save("raw_voice.mp3")
    subprocess.run([
        "ffmpeg", "-y", "-i", "raw_voice.mp3",
        "-af", "adelay=150|150,apad=pad_dur=0.25,loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
        output_wav
    ], check=True)

def generate_subtitles(audio_path: str, ass_path: str):
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio_path, word_timestamps=True)
    
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,74,&H0000FFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,5,40,40,100,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    def fmt_time(t: float) -> str:
        h = int(t // 3600)
        m = int((t % 3600) // 60)
        s = t % 60
        return f"{h}:{m:02d}:{s:05.2f}"

    lines = [header]
    words = [w for seg in segments for w in (seg.words or [])]
    
    for i in range(0, len(words), 3):
        chunk = words[i:i+3]
        start = fmt_time(chunk[0].start)
        end = fmt_time(chunk[-1].end)
        text = " ".join(w.word.strip().upper() for w in chunk)
        lines.append(f"Dialogue: 0,{start},{end},Default,,0,0,0,,{text}")

    with open(ass_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

def fetch_pixabay_clips(queries: list[str], output_dir: str = "clips") -> list[str]:
    os.makedirs(output_dir, exist_ok=True)
    api_key = os.environ["PIXABAY_API_KEY"]
    clip_paths = []
    for idx, query in enumerate(queries):
        resp = requests.get(
            "https://pixabay.com/api/videos/",
            params={
                "key": api_key,
                "q": query,
                "orientation": "vertical",
                "per_page": 5,
            },
            timeout=20,
        )
        resp.raise_for_status()
        hits = resp.json().get("hits", [])
        if not hits:
            continue
        videos = hits[0].get("videos", {})
        video_url = (
            videos.get("medium", {}).get("url")
            or videos.get("large", {}).get("url")
            or videos.get("small", {}).get("url")
        )
        if not video_url:
            continue
        clip_path = os.path.join(output_dir, f"clip_{idx}.mp4")
        with requests.get(video_url, stream=True, timeout=60) as r:
            r.raise_for_status()
            with open(clip_path, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
        clip_paths.append(clip_path)
    return clip_paths
def render_video(clips: list[str], audio_path: str, ass_path: str, output_mp4: str):
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", audio_path
    ]).decode().strip()
    total_duration = float(probe)
    clip_len = total_duration / len(clips)

    normalized_clips = []
    for idx, clip in enumerate(clips):
        norm = f"norm_{idx}.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-stream_loop", "-1", "-i", clip,
            "-t", f"{clip_len:.2f}",
            "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30",
            "-an", "-c:v", "libx264", "-preset", "fast", norm
        ], check=True)
        normalized_clips.append(norm)

    with open("concat.txt", "w") as f:
        for n in normalized_clips:
            f.write(f"file '{n}'\n")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "concat.txt",
        "-i", audio_path,
        "-vf", f"ass={ass_path}",
        "-af", "aresample=async=1:first_pts=0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "23",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        output_mp4
    ], check=True)

def upload_to_youtube(video_path: str, title: str, description: str):
    creds = Credentials.from_authorized_user_file(
        "youtube_token.json", ["https://www.googleapis.com/auth/youtube.upload"]
    )
    youtube = build("youtube", "v3", credentials=creds)

    body = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "categoryId": "22"
        },
        "status": {
            "privacyStatus": os.getenv("UPLOAD_PRIVACY", "private"),
            "selfDeclaredMadeForKids": False
        }
    }
    media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = request.execute()
    print(f"Uploaded successfully! Video ID: {response['id']}")

if __name__ == "__main__":
    data = generate_script(NICHE)
    print("Generated Title:", data["title"])
    asyncio.run(generate_voice(data["narration"], "voice.wav"))
    generate_subtitles("voice.wav", "subs.ass")
    clips = fetch_pixabay_clips(data["visual_queries"])
    render_video(clips, "voice.wav", "subs.ass", "final_short.mp4")
    if os.path.exists("youtube_token.json"):
        upload_to_youtube("final_short.mp4", data["title"], data["description"])
