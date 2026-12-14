from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
import urllib.request
import json
import re

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

PIPED_INSTANCES = [
    "https://kavin.rocks",
    "https://tokhmi.xyz",
    "https://piped.yt",
    "https://syncpundit.io"
]

def extract_video_id(url: str):
    match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url)
    if match:
        return match.group(1)
    raise ValueError("Invalid YouTube URL")

def fetch_piped_data(video_id: str):
    headers = {'User-Agent': 'Mozilla/5.0'}
    for instance in PIPED_INSTANCES:
        try:
            req = urllib.request.Request(f"{instance}/streams/{video_id}", headers=headers)
            with urllib.request.urlopen(req, timeout=8) as response:
                if response.status == 200:
                    return json.loads(response.read().decode())
        except Exception:
            continue
    raise Exception("All proxy servers are currently busy. Please try again.")

@app.get("/")
def home():
    return {"status": "Super Fast Proxy Server is Running!"}

@app.get("/info")
def get_info(url: str):
    try:
        video_id = extract_video_id(url)
        data = fetch_piped_data(video_id)
        seconds = data.get("duration", 0)
        mins, secs = divmod(seconds, 60)
        hours, mins = divmod(mins, 60)
        duration_str = f"{hours}:{mins:02d}:{secs:02d}" if hours else f"{mins}:{secs:02d}"
        
        return {
            "title": data.get("title", "YouTube Video"),
            "thumbnail": data.get("thumbnailUrl", ""),
            "duration": duration_str
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/download")
def download(url: str, format: str = "mp4"):
    try:
        video_id = extract_video_id(url)
        data = fetch_piped_data(video_id)
        
        if format == "mp3":
            audio_streams = data.get("audioStreams", [])
            if not audio_streams:
                raise Exception("No audio stream found")
            best_audio = max(audio_streams, key=lambda x: x.get("bitrate", 0))
            return RedirectResponse(url=best_audio["url"])
        else:
            video_streams = [s for s in data.get("videoStreams", []) if not s.get("videoOnly", True)]
            if not video_streams:
                video_streams = data.get("videoStreams", [])
            best_video = max(video_streams, key=lambda x: x.get("bitrate", 0))
            return RedirectResponse(url=best_video["url"])
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
