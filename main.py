from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
import yt_dlp

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

YDL_BASE_OPTS = {
    'quiet': True,
    'no_warnings': True,
    'extractor_args': {
        'youtube': {
            'player_client': ['android', 'ios']
        }
    },
}

@app.get("/")
def home():
    return {"status": "Super Fast Server is Running!"}

@app.get("/info")
def get_info(url: str):
    with yt_dlp.YoutubeDL(YDL_BASE_OPTS) as ydl:
        try:
            info = ydl.extract_info(url, download=False)
            return {
                "title": info.get("title", "Video"),
                "thumbnail": info.get("thumbnail", ""),
                "duration": info.get("duration_string", "")
            }
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

@app.get("/download")
def download(url: str, format: str = "mp4"):
    opts = {
        **YDL_BASE_OPTS,
        'format': 'best[ext=mp4]/best' if format == 'mp4' else 'bestaudio[ext=m4a]/bestaudio',
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        try:
            info = ydl.extract_info(url, download=False)
            direct_url = info['url']
            return RedirectResponse(url=direct_url)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
