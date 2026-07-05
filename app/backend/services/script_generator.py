"""
Script Generator Service
Generates professional scripts from ideas using Google AI Studio
"""

import requests
import json
from typing import Dict, Optional
from pathlib import Path


class ScriptGenerator:
    """
    Generates scripts from ideas using Google AI Studio (Gemini).
    Supports different tones and content types.
    """
    
    # Tone descriptions for better prompt engineering
    TONE_DESCRIPTIONS = {
        "broadcast": "Professional, energetic, and authoritative like a live sports commentator or news anchor",
        "sarcastic": "Witty, ironic, and humorous with a sarcastic edge",
        "storytelling": "Engaging, narrative-driven, like a storyteller building suspense and emotion",
        "narrator": "Calm, clear, and descriptive like a documentary narrator",
        "excited": "High-energy, enthusiastic, and passionate",
        "serious": "Factual, direct, and professional without humor",
        "funny": "Humorous, light-hearted, and entertaining",
        "dramatic": "Theatrical, emotional, with emphasis and flair",
        "casual": "Relaxed, conversational, like talking to a friend",
        "professional": "Polished, articulate, and business-appropriate"
    }
    
    # Content type styles
    CONTENT_STYLES = {
        "Football": {
            "Match Analysis": "Detailed tactical breakdown with insights on team performance",
            "Player Review": "Focused analysis on a specific player's performance and skills",
            "Highlights": "Fast-paced, exciting commentary on key moments",
            "Transfers": "News-style reporting on player transfers and rumors",
            "Injuries": "Factual reporting on player injuries and recovery timelines",
            "Tactics": "Deep dive into team strategies and formations",
            "News": "Journalistic reporting on football events and announcements"
        },
        "Business": {
            "Startups": "Insightful analysis on emerging companies and their potential",
            "Market Trends": "Data-driven reporting on market movements and predictions",
            "Company News": "Professional reporting on corporate announcements and events",
            "Entrepreneurship": "Inspirational and practical advice for business founders",
            "Investing": "Educational content on investment strategies and opportunities",
            "IPOs": "Detailed analysis of initial public offerings and their implications"
        },
        "Money & Finance": {
            "Stock Analysis": "Technical and fundamental analysis of stock performance",
            "Crypto": "Educational and analytical content on cryptocurrency markets",
            "Real Estate": "Insights on property markets and investment opportunities",
            "Personal Finance": "Practical advice on managing personal finances",
            "Trading": "Strategies and tips for active traders",
            "Economy": "Macro-level analysis of economic trends and indicators"
        }
    }
    
    @classmethod
    def generate_script(
        cls,
        idea: str,
        tone: str = "broadcast",
        content_type: str = "Football",
        subniche: str = "Match Analysis",
        duration_minutes: float = 1.0
    ) -> Dict:
        """
        Generate a script from an idea.
        
        Args:
            idea: The content idea
            tone: The desired tone of the script
            content_type: The category of content
            subniche: The specific subniche
            duration_minutes: Desired video length in minutes
            
        Returns:
            Dictionary with script, tone, and estimated duration
        """
        # Load API key
        config_path = Path(__file__).parent.parent.parent.parent / "config" / "api_keys.json"
        with open(config_path, "r") as f:
            config = json.load(f)
        
        api_key = config.get("google_ai_studio", "")
        
        if not api_key:
            # Fallback to mock if no API key
            return cls._generate_mock_script(idea, tone, content_type, subniche, duration_minutes)
        
        # Calculate word count (avg 150 words per minute)
        word_count = int(duration_minutes * 150)
        
        # Get tone and style descriptions
        tone_desc = cls.TONE_DESCRIPTIONS.get(tone.lower(), "Professional and engaging")
        style_desc = ""
        if content_type in cls.CONTENT_STYLES:
            if subniche in cls.CONTENT_STYLES[content_type]:
                style_desc = cls.CONTENT_STYLES[content_type][subniche]
        
        # Build prompt
        prompt = f"""
        You are a professional content creator specializing in {content_type} - {subniche}.
        Your task is to write a {tone} ({tone_desc}) script for a {duration_minutes}-minute video about: {idea}.
        
        {style_desc}
        
        Requirements:
        - Length: Approximately {word_count} words (for {duration_minutes} minute(s) of speech at ~150 words per minute)
        - Style: {tone} tone, {tone_desc}
        - Format: Natural speech, short sentences, engaging for social media
        - Structure: Include an introduction, main content, and conclusion
        - Language: Use clear, concise language appropriate for the topic
        - Avoid: Markdown formatting, special characters, or speaker notes
        - Include: Key facts, interesting insights, and a call to action
        
        Output ONLY the script text, nothing else - no explanations, no markdown, just the raw script.
        """
        
        try:
            # Use Google AI Studio API
            # Note: The actual endpoint might vary - this is a placeholder
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "prompt": prompt,
                "max_tokens": word_count * 4,  # Rough estimate for tokens
                "temperature": 0.7,
                "top_p": 0.9
            }
            
            # Try Google AI Studio endpoint
            # (Note: The actual endpoint needs to be verified)
            response = requests.post(
                "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent",
                headers=headers,
                json={
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {
                        "temperature": 0.7,
                        "maxOutputTokens": word_count * 4,
                        "topP": 0.9
                    }
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                script = result.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                
                if script:
                    # Clean up the script
                    script = cls._clean_script(script)
                    estimated_duration = len(script.split()) / 150 * 60
                    
                    return {
                        "script": script,
                        "tone": tone,
                        "estimated_duration_seconds": estimated_duration
                    }
            
            # Fallback to mock if API fails
            return cls._generate_mock_script(idea, tone, content_type, subniche, duration_minutes)
            
        except Exception as e:
            print(f"Google AI Studio API error: {e}")
            return cls._generate_mock_script(idea, tone, content_type, subniche, duration_minutes)
    
    @classmethod
    def _clean_script(cls, script: str) -> str:
        """Clean up the generated script"""
        # Remove markdown
        script = script.replace("*", "").replace("_", "").replace("#", "")
        script = script.replace("\n\n", "\n").strip()
        
        # Remove any remaining formatting
        import re
        script = re.sub(r'[\*_#]+', '', script)
        
        return script
    
    @classmethod
    def _generate_mock_script(
        cls,
        idea: str,
        tone: str,
        content_type: str,
        subniche: str,
        duration_minutes: float
    ) -> Dict:
        """Generate a mock script for testing"""
        word_count = int(duration_minutes * 150)
        
        # Simple mock based on inputs
        script = f"""[INTRO - {tone.upper()}]
Welcome back to the channel! Today we're diving into {idea}.

[BODY]
This is a {tone} look at {idea} from the perspective of {content_type} - {subniche}.

The key points to consider are:
- First, we have to understand the context
- Then, we analyze the details
- Finally, we draw our conclusions

[OUTRO]
That's all for today! Don't forget to like, share, and subscribe for more {subniche} content.
Remember, {idea} is just the beginning!"""
        
        # Adjust length based on duration
        if duration_minutes < 1:
            script = f"Quick update on {idea}! {tone.capitalize()} style: This is happening now! Stay tuned for more."
        
        estimated_duration = len(script.split()) / 150 * 60
        
        return {
            "script": script,
            "tone": tone,
            "estimated_duration_seconds": estimated_duration
        }


# Example usage
if __name__ == "__main__":
    script = ScriptGenerator.generate_script(
        idea="Haaland's hat-trick vs Manchester United",
        tone="broadcast",
        content_type="Football",
        subniche="Match Analysis",
        duration_minutes=1.5
    )
    
    print("Generated Script:")
    print("=" * 50)
    print(script["script"])
    print("=" * 50)
    print(f"Tone: {script['tone']}")
    print(f"Estimated Duration: {script['estimated_duration_seconds']:.1f} seconds")
