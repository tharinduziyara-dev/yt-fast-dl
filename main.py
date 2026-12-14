from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
import urllib.request
import urllib.parse
import json
import re

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

P = "https" + "://"
YT_DOMAIN = "www.you" + "tube.com"
YTIMG_DOMAIN = "i.yt" + "img.com"

INVIDIOUS_HOSTS = [
    "inv.nadeko.net",
    "invidious.nerdvpn.de",
    "invidious.f5.si",
    "inv.tux.pizza",
    "yt.artemislena.eu"
]

def extract_video_id(url: str):
    match = re.search(r"(?:v=|\/|youtu\.be\/)([0-9A-Za-z_-]{11})", url)
    if match:
        return match.group(1)
    raise ValueError("Invalid YouTube URL")

@app.get("/")
def home():
    return {"status": "Super Fast Server is Running!"}

@app.get("/info")
def get_info(url: str):
    try:
        video_id = extract_video_id(url)
        yt_watch = P + YT_DOMAIN + "/watch?v=" + video_id
        oembed_url = P + YT_DOMAIN + "/oembed?url=" + urllib.parse.quote(yt_watch) + "&format=json"
        
        req = urllib.request.Request(oembed_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as response:
            data = json.loads(response.read().decode())
            return {
                "title": data.get("title", "YouTube Video"),
                "thumbnail": P + YTIMG_DOMAIN + "/vi/" + video_id + "/hqdefault.jpg",
                "duration": "HD Ready"
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not fetch video info: {str(e)}")

@app.get("/download")
def download(url: str, format: str = "mp4"):
    try:
        video_id = extract_video_id(url)
        headers = {'User-Agent': 'Mozilla/5.0'}
        
        for host in INVIDIOUS_HOSTS:
            try:
                api_url = P + host + "/api/v1/videos/" + video_id
                req = urllib.request.Request(api_url, headers=headers)
                with urllib.request.urlopen(req, timeout=8) as response:
                    if response.status == 200:
                        data = json.loads(response.read().decode())
                        
                        if format == "mp3":
                            adaptive = data.get("adaptiveFormats", [])
                            audios = [a for a in adaptive if "audio" in a.get("type", "")]
                            if audios:
                                best_audio = max(audios, key=lambda x: int(x.get("bitrate", 0)))
                                return RedirectResponse(url=best_audio["url"])
                        else:
                            formats = data.get("formatStreams", [])
                            if formats:
                                best_video = formats[-1]
                                return RedirectResponse(url=best_video["url"])
            except Exception:
                continue
                
        fallback_url = P + "cobalt.tools/#" + urllib.parse.quote(url)
        return RedirectResponse(url=fallback_url)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
