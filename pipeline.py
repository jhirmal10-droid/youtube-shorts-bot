import os
import json
import subprocess
import requests
from dotenv import load_dotenv
from google import genai
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY")
NICHE = os.getenv("CHANNEL_NICHE", "funny real-life animal reactions and cute pets")

def generate_animal_queries(niche: str) -> dict:
    client = genai.Client(api_key=GEMINI_API_KEY)
    prompt = f"""
    Create metadata and 4 simple Pixabay stock video search queries for a funny, lighthearted animal YouTube Short about: {niche}.
    No horror, no narrator, and no subtitles.
    Each query in visual_queries MUST be 1 to 2 simple words that find expressive animal close-ups on Pixabay (e.g., "funny dog", "cat face", "cute puppy", "monkey", "duck").
    Return ONLY valid JSON:
    {{
        "title": "Catchy funny animal title under 60 chars #Shorts",
        "description": "2-sentence fun description with animal hashtags #Shorts #FunnyAnimals",
        "visual_queries": ["query 1", "query 2", "query 3", "query 4"]
    }}
    """
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={"response_mime_type": "application/json"}
    )
    return json.loads(response.text)

def fetch_pixabay_clips(queries: list[str], output_dir: str = "clips") -> list[str]:
    os.makedirs(output_dir, exist_ok=True)
    clip_paths = []
    for idx, query in enumerate(queries):
        resp = requests.get(
            "https://pixabay.com/api/videos/",
            params={"key": PIXABAY_API_KEY, "q": query, "orientation": "vertical", "per_page": 5},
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

def render_silent_or_natural_video(clips: list[str], output_mp4: str):
    normalized_clips = []
    for idx, clip in enumerate(clips):
        norm = f"norm_{idx}.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-stream_loop", "-1", "-i", clip,
            "-f", "lavfi", "-t", "4", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
            "-t", "4",
            "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30",
            "-map", "0:v:0", "-map", "0:a?", "-map", "1:a:0",
            "-c:v", "libx264", "-preset", "fast",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-shortest", norm
        ], check=True)
        normalized_clips.append(norm)

    with open("concat.txt", "w") as f:
        for n in normalized_clips:
            f.write(f"file '{n}'\n")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "concat.txt",
        "-c:v", "libx264", "-preset", "medium", "-crf", "23",
        "-c:a", "aac", "-b:a", "192k",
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
            "categoryId": "15"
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
    data = generate_animal_queries(NICHE)
    print("Generated Title:", data["title"])
    clips = fetch_pixabay_clips(data["visual_queries"])
    render_silent_or_natural_video(clips, "final_short.mp4")
    if os.path.exists("youtube_token.json"):
        upload_to_youtube("final_short.mp4", data["title"], data["description"])
