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

@app.get("/")
@app.get("/api")
def home():
    return {"status": "Super Fast Server is Running!"}

@app.get("/info")
@app.get("/api/info")
def get_info(url: str):
    ydl_opts = {'quiet': True, 'no_warnings': True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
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
@app.get("/api/download")
def download(url: str, format: str = "mp4"):
    ydl_opts = {
        'format': 'best[ext=mp4]/best' if format == 'mp4' else 'bestaudio[ext=m4a]/bestaudio',
        'quiet': True
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            info = ydl.extract_info(url, download=False)
            direct_url = info['url']
            return RedirectResponse(url=direct_url)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
