from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import yt_dlp
import subprocess
import urllib.parse

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"status": "Server is running!"}

@app.get("/info")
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
def download(url: str, format: str = "mp4"):
    ydl_opts = {
        'format': 'best[ext=mp4]/best' if format == 'mp4' else 'bestaudio/best',
        'quiet': True
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        title = info.get("title", "download").replace('"', '')
        encoded_title = urllib.parse.quote(title)
        stream_url = info['url']

    if format == "mp3":
        cmd = [
            'ffmpeg', '-i', stream_url,
            '-vn', '-ab', '192k', '-ar', '44100', '-f', 'mp3', 'pipe:1'
        ]
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        return StreamingResponse(
            process.stdout,
            media_type="audio/mpeg",
            headers={"Content-Disposition": f"attachment; filename*=UTF-8''{encoded_title}.mp3"}
        )
    else:
        cmd = ['ffmpeg', '-i', stream_url, '-c', 'copy', '-movflags', 'frag_keyframe+empty_moov', '-f', 'mp4', 'pipe:1']
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        return StreamingResponse(
            process.stdout,
            media_type="video/mp4",
            headers={"Content-Disposition": f"attachment; filename*=UTF-8''{encoded_title}.mp4"}
        )
