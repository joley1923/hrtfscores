"""
Video Editor Service
Creates videos using Shotstack API
"""

import requests
import json
import time
import uuid
from pathlib import Path
from typing import Dict, List, Optional


class VideoEditor:
    """
    Video editing service using Shotstack API.
    Combines audio, images, videos, and captions into a finished video.
    """
    
    BASE_URL = "https://api.shotstack.io/v1"
    
    @classmethod
    def create_video(
        cls,
        script: str,
        audio_path: str,
        media_paths: List[str],
        caption_style: str = "instagram",
        output_resolution: str = "hd"
    ) -> str:
        """
        Create a video using Shotstack.
        
        Args:
            script: The script text for captions
            audio_path: Path to the audio file
            media_paths: List of paths to image/video files
            caption_style: Style of captions (instagram, highlighted, monoline)
            output_resolution: Output resolution (sd, hd, fhd)
            
        Returns:
            URL to the rendered video
        """
        config_path = Path(__file__).parent.parent.parent.parent / "config" / "api_keys.json"
        with open(config_path, "r") as f:
            config = json.load(f)
        
        api_key = config.get("shotstack", {}).get("production", "")
        
        if not api_key:
            raise Exception("Shotstack API key not configured")
        
        headers = {
            "x-api-key": api_key,
            "Content-Type": "application/json"
        }
        
        # Calculate timing
        word_count = len(script.split())
        total_duration = (word_count / 150) * 60  # ~150 words per minute
        
        # Build timeline
        timeline = cls._build_timeline(script, audio_path, media_paths, total_duration, caption_style)
        
        payload = {
            "timeline": timeline,
            "output": {
                "format": "mp4",
                "resolution": output_resolution
            }
        }
        
        try:
            # Start rendering
            endpoint = f"{cls.BASE_URL}/render"
            response = requests.post(endpoint, headers=headers, json=payload)
            
            if response.status_code not in [200, 201]:
                raise Exception(f"Shotstack error: {response.text}")
            
            render_data = response.json()
            
            # Check for success
            if not render_data.get("success"):
                raise Exception(f"Shotstack error: {render_data.get('message', 'Unknown error')}")
            
            render_id = render_data["response"]["id"]
            
            # Poll for completion
            status_endpoint = f"{cls.BASE_URL}/render/{render_id}"
            max_attempts = 30
            
            for attempt in range(max_attempts):
                time.sleep(10)  # Wait 10 seconds between checks
                
                status_response = requests.get(status_endpoint, headers=headers)
                status_data = status_response.json()
                
                if status_data.get("status") == "completed":
                    video_url = status_data.get("url") or status_data.get("response", {}).get("url")
                    if video_url:
                        return video_url
                    else:
                        raise Exception("Video URL not found in response")
                
                elif status_data.get("status") == "failed":
                    error_msg = status_data.get("error", "Unknown error")
                    raise Exception(f"Rendering failed: {error_msg}")
                
                # Log progress
                status = status_data.get("status", "unknown")
                print(f"Rendering status: {status} (attempt {attempt + 1}/{max_attempts})")
            
            raise Exception("Rendering timeout - took too long to complete")
            
        except Exception as e:
            raise Exception(f"Video editing failed: {str(e)}")
    
    @classmethod
    def _build_timeline(
        cls,
        script: str,
        audio_path: str,
        media_paths: List[str],
        total_duration: float,
        caption_style: str
    ) -> Dict:
        """
        Build Shotstack timeline JSON.
        
        Args:
            script: The script text
            audio_path: Path to audio file
            media_paths: List of media file paths
            total_duration: Total video duration in seconds
            caption_style: Caption style
            
        Returns:
            Shotstack timeline JSON
        """
        # Split script into sentences
        sentences = [s.strip() for s in script.split(".") if s.strip()]
        
        # Calculate duration per media (3-4 seconds)
        media_duration = 3.5
        
        # Build tracks
        tracks = []
        
        # 1. Media track (images/videos)
        media_clips = []
        for i, media_path in enumerate(media_paths):
            start_time = i * media_duration
            
            # Determine asset type
            if media_path.lower().endswith(('.mp4', '.mov', '.webm', '.avi')):
                asset_type = "video"
            else:
                asset_type = "image"
            
            media_clips.append({
                "asset": {
                    "type": asset_type,
                    "src": media_path
                },
                "start": start_time,
                "length": min(media_duration, total_duration - start_time),
                "position": "center",
                "scale": "crop"
            })
        
        if media_clips:
            tracks.append({"clips": media_clips})
        
        # 2. Caption track
        caption_clips = []
        for i, sentence in enumerate(sentences):
            start_time = i * media_duration
            
            # Caption styling
            if caption_style.lower() == "highlighted":
                color = "#FFFF00"  # Yellow
                background = "rgba(0,0,0,0.7)"
            elif caption_style.lower() == "instagram":
                color = "#FFFFFF"
                background = "rgba(0,0,0,0.5)"
            elif caption_style.lower() == "monoline":
                color = "#FFFFFF"
                background = "transparent"
            else:
                color = "#FFFFFF"
                background = "transparent"
            
            caption_clips.append({
                "asset": {
                    "type": "text",
                    "text": sentence,
                    "style": "minimal",
                    "color": color,
                    "background": background,
                    "size": "large",
                    "font": "Arial"
                },
                "start": start_time,
                "length": min(media_duration, total_duration - start_time),
                "position": "bottom",
                "offset": {"y": 100}
            })
        
        if caption_clips:
            tracks.append({"clips": caption_clips})
        
        # 3. Audio track
        audio_clips = [{
            "asset": {
                "type": "audio",
                "src": audio_path
            },
            "start": 0,
            "length": total_duration
        }]
        
        tracks.append({"clips": audio_clips})
        
        return {
            "background": "#000000",
            "tracks": tracks
        }
    
    @classmethod
    def get_render_status(cls, render_id: str) -> Dict:
        """Get the status of a render job"""
        config_path = Path(__file__).parent.parent.parent.parent / "config" / "api_keys.json"
        with open(config_path, "r") as f:
            config = json.load(f)
        
        api_key = config.get("shotstack", {}).get("production", "")
        
        if not api_key:
            raise Exception("Shotstack API key not configured")
        
        headers = {
            "x-api-key": api_key
        }
        
        endpoint = f"{cls.BASE_URL}/render/{render_id}"
        response = requests.get(endpoint, headers=headers)
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to get render status: {response.text}")


# Example usage
if __name__ == "__main__":
    # Test with mock data
    script = "This is a test script. It has multiple sentences. Each sentence will be a caption."
    audio_path = "https://example.com/audio.mp3"
    media_paths = [
        "https://example.com/image1.jpg",
        "https://example.com/image2.jpg",
        "https://example.com/image3.jpg"
    ]
    
    try:
        # This will fail without a valid API key, but tests the method
        timeline = VideoEditor._build_timeline(script, audio_path, media_paths, 10.0, "instagram")
        print("✅ Timeline built successfully!")
        print(json.dumps(timeline, indent=2))
    except Exception as e:
        print(f"❌ Error: {e}")
