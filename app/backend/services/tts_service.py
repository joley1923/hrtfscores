"""
TTS Service
Converts text to speech using ElevenLabs API
"""

import requests
import json
import os
import uuid
from pathlib import Path
from typing import Dict, Optional


class TTSService:
    """
    Text-to-Speech service using ElevenLabs API.
    Supports different voices and speed control.
    """
    
    BASE_URL = "https://api.elevenlabs.io/v1"
    
    # Common voice IDs
    VOICES = {
        "roger": "CwhRBWXzGAHq8TQ4Fs17",  # Roger - Laid-Back, Casual, Resonant
        "sarah": "EXAVITQu4vr4xnSDxMaL",  # Sarah - Mature, Reassuring, Confident
        "laura": "FGY2WhTYpPnrIDTdsKH5",  # Laura - Enthusiast, Quirky Attitude
        "davis": "D38z5yP2rs27cDZq9w2B",  # Davis - Warm, Friendly, Conversational
        "emily": "LcfcDJNUP1GQjkzn1xUU",  # Emily - Soft, Gentle, Calm
        "arthur": "21m00Tcm4TlvDq8ikWAM0",  # Arthur - Professional, Clear, Authoritative
    }
    
    @classmethod
    def get_voices(cls) -> Dict:
        """Get available voices from ElevenLabs"""
        config_path = Path(__file__).parent.parent.parent.parent / "config" / "api_keys.json"
        with open(config_path, "r") as f:
            config = json.load(f)
        
        api_key = config.get("elevenlabs", "")
        
        if not api_key:
            return cls.VOICES
        
        try:
            headers = {
                "xi-api-key": api_key
            }
            
            response = requests.get(f"{cls.BASE_URL}/voices", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                voices = {}
                for voice in data.get("voices", []):
                    voices[voice.get("name", "unknown").lower()] = voice.get("voice_id")
                return voices
            else:
                return cls.VOICES
                
        except Exception as e:
            print(f"Error fetching voices: {e}")
            return cls.VOICES
    
    @classmethod
    def text_to_speech(
        cls,
        text: str,
        voice_id: str = "21m00Tcm4TlvDq8ikWAM0",
        speed: float = 1.0,
        output_path: Optional[str] = None
    ) -> str:
        """
        Convert text to speech.
        
        Args:
            text: Text to convert to speech
            voice_id: ElevenLabs voice ID
            speed: Speech speed (0.5 to 2.0)
            output_path: Optional path to save the audio file
            
        Returns:
            Path to the generated audio file
        """
        config_path = Path(__file__).parent.parent.parent.parent / "config" / "api_keys.json"
        with open(config_path, "r") as f:
            config = json.load(f)
        
        api_key = config.get("elevenlabs", "")
        
        if not api_key:
            raise Exception("ElevenLabs API key not configured")
        
        headers = {
            "xi-api-key": api_key,
            "Content-Type": "application/json"
        }
        
        # Voice settings
        voice_settings = {
            "stability": 0.5,
            "similarity_boost": 0.5,
            "style": 0.0,
            "use_speaker_boost": True
        }
        
        payload = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": voice_settings,
            "speed": speed
        }
        
        try:
            endpoint = f"{cls.BASE_URL}/text-to-speech/{voice_id}"
            response = requests.post(endpoint, headers=headers, json=payload)
            
            if response.status_code != 200:
                raise Exception(f"ElevenLabs error: {response.text}")
            
            # Determine output path
            if not output_path:
                audio_id = str(uuid.uuid4())
                output_dir = Path(__file__).parent.parent.parent / "assets" / "audio"
                output_dir.mkdir(parents=True, exist_ok=True)
                output_path = str(output_dir / f"{audio_id}.mp3")
            
            # Save audio file
            with open(output_path, "wb") as f:
                f.write(response.content)
            
            return output_path
            
        except Exception as e:
            raise Exception(f"TTS failed: {str(e)}")
    
    @classmethod
    def text_to_speech_url(
        cls,
        text: str,
        voice_id: str = "21m00Tcm4TlvDq8ikWAM0",
        speed: float = 1.0
    ) -> str:
        """
        Convert text to speech and return a URL (for API responses).
        
        Args:
            text: Text to convert to speech
            voice_id: ElevenLabs voice ID
            speed: Speech speed (0.5 to 2.0)
            
        Returns:
            URL to the generated audio file
        """
        # Generate the audio file
        audio_path = cls.text_to_speech(text, voice_id, speed)
        
        # Convert to URL (for local development)
        # In production, this would be a public URL
        return f"file://{audio_path}"


# Example usage
if __name__ == "__main__":
    # Test TTS
    audio_path = TTSService.text_to_speech(
        text="Hello world! This is a test of the ElevenLabs text-to-speech service.",
        voice_id="21m00Tcm4TlvDq8ikWAM0",
        speed=1.3
    )
    
    print(f"✅ Audio generated: {audio_path}")
    print(f"File size: {os.path.getsize(audio_path)} bytes")
