"""
AutoContent Studio - Backend API
FastAPI server for end-to-end content creation
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
import json
import uuid
import time
import requests
import asyncio
from pathlib import Path

# Import services
from services.script_generator import ScriptGenerator
from services.tts_service import TTSService
from services.media_sourcer import MediaSourcer
from services.video_editor import VideoEditor

# Load API keys
config_path = Path(__file__).parent.parent.parent / "config" / "api_keys.json"
with open(config_path, "r") as f:
    API_KEYS = json.load(f)

app = FastAPI(
    title="AutoContent Studio API",
    description="End-to-end AI content creation",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== MODELS ====================

class IdeaInput(BaseModel):
    idea: str
    content_type: str = "Football"
    subniche: str = "Match Analysis"
    duration_minutes: float = 1.0
    tone: str = "broadcast"


class ScriptOutput(BaseModel):
    script: str
    tone: str
    estimated_duration_seconds: float


class TTSInput(BaseModel):
    text: str
    voice_id: str = "21m00Tcm4TlvDq8ikWAM0"
    speed: float = 1.3


class MediaSearchInput(BaseModel):
    query: str
    content_type: str = "Football"
    subniche: str = "Match Analysis"
    media_type: str = "image"
    max_results: int = 10


class VideoEditInput(BaseModel):
    script: str
    audio_url: str
    media_urls: List[str]
    caption_style: str = "instagram"


class ContentOutput(BaseModel):
    video_url: Optional[str] = None
    title: str
    description: str
    hashtags: List[str]
    script: str
    audio_url: Optional[str] = None
    media_used: List[str]


# ==================== API ENDPOINTS ====================

@app.post("/generate-script", response_model=ScriptOutput)
async def generate_script(input: IdeaInput):
    """Generate a script from an idea"""
    try:
        script_data = ScriptGenerator.generate_script(
            idea=input.idea,
            tone=input.tone,
            content_type=input.content_type,
            subniche=input.subniche,
            duration_minutes=input.duration_minutes
        )
        return ScriptOutput(**script_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Script generation failed: {str(e)}")


@app.post("/text-to-speech", response_model=str)
async def text_to_speech(input: TTSInput):
    """Convert text to speech"""
    try:
        audio_path = TTSService.text_to_speech(
            text=input.text,
            voice_id=input.voice_id,
            speed=input.speed
        )
        return audio_path
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS failed: {str(e)}")


@app.post("/search-media", response_model=List[Dict])
async def search_media(input: MediaSearchInput):
    """Search for media (images/videos)"""
    try:
        media_items = MediaSourcer.search(
            query=input.query,
            content_type=input.content_type,
            subniche=input.subniche,
            media_type=input.media_type,
            max_results=input.max_results
        )
        return media_items
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Media search failed: {str(e)}")


@app.post("/create-video", response_model=ContentOutput)
async def create_video(
    script: str = Form(...),
    audio_url: str = Form(...),
    media_urls: List[str] = Form(...),
    caption_style: str = Form("instagram"),
    content_type: str = Form("Football"),
    subniche: str = Form("Match Analysis"),
    idea: str = Form("Content Idea")
):
    """Create a full video from script, audio, and media"""
    try:
        # Create video using Shotstack
        video_url = VideoEditor.create_video(
            script=script,
            audio_path=audio_url,
            media_paths=media_urls,
            caption_style=caption_style
        )
        
        # Generate metadata
        title = f"{idea} - {subniche} | {content_type}"
        description = f"Check out this {subniche} content about {idea}. Created with AutoContent Studio."
        hashtags = [
            content_type.lower().replace(" ", ""),
            subniche.lower().replace(" ", ""),
            "contentcreation",
            "aigenerated",
            "autocontent"
        ]
        
        return ContentOutput(
            video_url=video_url,
            title=title,
            description=description,
            hashtags=hashtags,
            script=script,
            audio_url=audio_url,
            media_used=media_urls
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Video creation failed: {str(e)}")


@app.get("/")
async def root():
    return {"message": "AutoContent Studio API is running!"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
