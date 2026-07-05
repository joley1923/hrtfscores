"""
AutoContent Studio - Frontend
Streamlit UI for the content creation app
"""

import streamlit as st
import requests
import json
import os
from typing import List, Dict, Optional
from io import BytesIO
import base64

# Backend URL
BACKEND_URL = "http://localhost:8000"

# Content types and subniches
CONTENT_TYPES = {
    "Football": ["Match Analysis", "Player Review", "Highlights", "Transfers", "Injuries", "Tactics", "News"],
    "Business": ["Startups", "Market Trends", "Company News", "Entrepreneurship", "Investing", "IPOs"],
    "Money & Finance": ["Stock Analysis", "Crypto", "Real Estate", "Personal Finance", "Trading", "Economy"],
    "Stories & Narratives": ["True Crime", "Motivational", "Biography", "Documentary", "History", "Mystery"],
    "Technology": ["AI", "Gadgets", "Software", "Cybersecurity", "Innovation", "Reviews"],
    "Entertainment": ["Movies", "Music", "Celebrities", "TV Shows", "Gaming", "Streaming"],
    "Lifestyle": ["Travel", "Fashion", "Food", "Fitness", "Health", "Relationships"],
}

TONES = [
    "Broadcast", "Sarcastic", "Storytelling", "Narrator", 
    "Excited", "Serious", "Funny", "Dramatic", "Casual", "Professional"
]

VOICES = {
    "Male - Professional": "21m00Tcm4TlvDq8ikWAM0",
    "Female - Warm": "AZnzlk1XvdvUeBnXuU7v",
    "Male - Deep": "D38z5yP2rs27cDZq9w2B",
    "Female - Energetic": "EXAVITQu4vr4xnSDxMaL",
}

CAPTION_STYLES = ["Instagram", "Monoline", "Highlighted", "Subtitles"]


def main():
    st.set_page_config(
        page_title="AutoContent Studio",
        page_icon="🎬",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🎬 AutoContent Studio")
    st.markdown("**Turn your ideas into publish-ready content in minutes!**")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Content Type Selection
        st.subheader("Content Category")
        content_type = st.selectbox(
            "Select Content Type",
            options=list(CONTENT_TYPES.keys()),
            index=0
        )
        
        subniche = st.selectbox(
            "Select Subniche",
            options=CONTENT_TYPES[content_type],
            index=0
        )
        
        # Custom content type
        custom_content = st.checkbox("Custom Content Type")
        if custom_content:
            content_type = st.text_input("Enter Content Type", value=content_type)
            subniche = st.text_input("Enter Subniche", value=subniche)
        
        st.divider()
        
        # Tone Selection
        st.subheader("🎭 Script Tone")
        tone = st.selectbox("Select Tone", options=TONES, index=0)
        
        st.divider()
        
        # Voice Settings
        st.subheader("🔊 Voice Settings")
        voice_name = st.selectbox("Select Voice", options=list(VOICES.keys()), index=0)
        voice_id = VOICES[voice_name]
        speed = st.slider("Speech Speed", min_value=0.8, max_value=1.5, value=1.3, step=0.1)
        
        st.divider()
        
        # Duration
        st.subheader("⏱️ Duration")
        duration = st.slider("Video Length (minutes)", min_value=0.5, max_value=10.0, value=1.0, step=0.5)
        
        st.divider()
        
        # Caption Style
        st.subheader("📝 Caption Style")
        caption_style = st.selectbox("Select Style", options=CAPTION_STYLES, index=0)
    
    # Main Content
    st.header("📝 Step 1: Enter Your Idea")
    idea = st.text_area(
        "What's your content idea?",
        placeholder="Example: Haaland's hat-trick vs Manchester United",
        height=100
    )
    
    if not idea:
        st.warning("Please enter an idea to get started!")
        return
    
    # Step 2: Generate Script
    st.header("📜 Step 2: Generate Script")
    
    if st.button("✨ Generate Script", type="primary"):
        with st.spinner("Generating script..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/generate-script",
                    json={
                        "idea": idea,
                        "content_type": content_type,
                        "subniche": subniche,
                        "duration_minutes": duration,
                        "tone": tone.lower()
                    }
                )
                
                if response.status_code == 200:
                    script_data = response.json()
                    st.session_state.script = script_data["script"]
                    st.session_state.script_duration = script_data["estimated_duration_seconds"]
                    
                    st.success("Script generated successfully!")
                    
                    # Display script
                    st.subheader("Generated Script")
                    st.text_area(
                        "Script",
                        value=st.session_state.script,
                        height=300,
                        key="script_display"
                    )
                    
                    # Manual edit
                    if st.button("Edit Script Manually"):
                        st.session_state.editing_script = True
                    
                    if "editing_script" in st.session_state and st.session_state.editing_script:
                        new_script = st.text_area(
                            "Edit your script",
                            value=st.session_state.script,
                            height=300,
                            key="script_edit"
                        )
                        if st.button("Save Script"):
                            st.session_state.script = new_script
                            st.session_state.editing_script = False
                            st.success("Script saved!")
                else:
                    st.error(f"Failed to generate script: {response.text}")
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")
    
    # Step 3: Generate Voiceover
    if "script" in st.session_state:
        st.header("🎤 Step 3: Generate Voiceover")
        
        if st.button("🔊 Generate Voiceover"):
            with st.spinner("Generating voiceover..."):
                try:
                    response = requests.post(
                        f"{BACKEND_URL}/text-to-speech",
                        json={
                            "text": st.session_state.script,
                            "voice_id": voice_id,
                            "speed": speed
                        }
                    )
                    
                    if response.status_code == 200:
                        audio_path = response.json()
                        st.session_state.audio_path = audio_path
                        st.success("Voiceover generated!")
                        
                        # Play audio
                        st.audio(audio_path, format="audio/mp3")
                    else:
                        st.error(f"Failed to generate voiceover: {response.text}")
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    # Step 4: Source Media
    if "script" in st.session_state:
        st.header("🖼️ Step 4: Source Media")
        
        # Calculate how many media items we need
        script_words = len(st.session_state.script.split())
        words_per_second = 150 / 60  # 150 words per minute
        total_seconds = script_words / words_per_second
        media_count = int(total_seconds / 3.5) + 1  # ~3.5 seconds per media
        
        st.info(f"📊 Estimated media needed: **{media_count} items** (3-4 seconds each)")
        
        media_query = st.text_input(
            "Search query for media",
            value=idea,
            placeholder="Example: Haaland goals vs Manchester United"
        )
        
        media_type = st.radio("Media Type", options=["Images", "Videos", "Both"], horizontal=True)
        
        if st.button("🔍 Search for Media"):
            with st.spinner("Searching for media..."):
                try:
                    # Search for images
                    if media_type in ["Images", "Both"]:
                        response = requests.post(
                            f"{BACKEND_URL}/search-media",
                            json={
                                "query": media_query,
                                "media_type": "image",
                                "max_results": media_count
                            }
                        )
                        if response.status_code == 200:
                            st.session_state.image_urls = response.json()
                        else:
                            st.error(f"Failed to search images: {response.text}")
                    
                    # Search for videos
                    if media_type in ["Videos", "Both"]:
                        response = requests.post(
                            f"{BACKEND_URL}/search-media",
                            json={
                                "query": media_query,
                                "media_type": "video",
                                "max_results": media_count // 2  # Fewer videos
                            }
                        )
                        if response.status_code == 200:
                            st.session_state.video_urls = response.json()
                        else:
                            st.error(f"Failed to search videos: {response.text}")
                    
                    st.success("Media found!")
                    
                    # Display media
                    st.subheader("Found Media")
                    
                    if "image_urls" in st.session_state:
                        st.write("### Images")
                        for url in st.session_state.image_urls[:5]:  # Show first 5
                            st.image(url, width=200)
                    
                    if "video_urls" in st.session_state:
                        st.write("### Videos")
                        for url in st.session_state.video_urls[:3]:  # Show first 3
                            st.video(url)
                            
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    # Step 5: Create Video
    if ("script" in st.session_state and 
        "audio_path" in st.session_state and 
        ("image_urls" in st.session_state or "video_urls" in st.session_state)):
        
        st.header("🎬 Step 5: Create Video")
        
        all_media_urls = []
        if "image_urls" in st.session_state:
            all_media_urls.extend(st.session_state.image_urls)
        if "video_urls" in st.session_state:
            all_media_urls.extend(st.session_state.video_urls)
        
        st.info(f"📁 Media to use: **{len(all_media_urls)} items**")
        
        if st.button("🚀 Create Final Video", type="primary"):
            with st.spinner("Creating video (this may take a few minutes)..."):
                try:
                    # Prepare form data
                    data = {
                        "script": st.session_state.script,
                        "audio_url": st.session_state.audio_path,
                        "media_urls": all_media_urls[:10],  # Limit to 10
                        "caption_style": caption_style.lower()
                    }
                    
                    # Convert to form data for file uploads
                    files = []
                    for i, url in enumerate(data["media_urls"]):
                        files.append((f"media_urls[{i}]", (None, url)))
                    
                    response = requests.post(
                        f"{BACKEND_URL}/create-video",
                        data={
                            "script": data["script"],
                            "audio_url": data["audio_url"],
                            "caption_style": data["caption_style"]
                        },
                        files=files
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        st.session_state.video_url = result["video_url"]
                        st.session_state.title = result["title"]
                        st.session_state.description = result["description"]
                        st.session_state.hashtags = result["hashtags"]
                        
                        st.success("🎉 Video created successfully!")
                        
                        # Display results
                        st.subheader("Your Finished Content")
                        
                        st.write("### 🎥 Video")
                        st.video(st.session_state.video_url)
                        
                        st.write("### 📌 Metadata")
                        st.write(f"**Title:** {st.session_state.title}")
                        st.write(f"**Description:** {st.session_state.description}")
                        st.write(f"**Hashtags:** {', '.join(st.session_state.hashtags)}")
                        
                        # Download button
                        st.download_button(
                            label="📥 Download Video",
                            data=st.session_state.video_url,
                            file_name="content.mp4",
                            mime="video/mp4"
                        )
                        
                        # Copy metadata
                        if st.button("📋 Copy Metadata"):
                            metadata_text = f"{st.session_state.title}\n\n{st.session_state.description}\n\n{' '.join(st.session_state.hashtags)}"
                            st.code(metadata_text)
                            
                    else:
                        st.error(f"Failed to create video: {response.text}")
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")


if __name__ == "__main__":
    main()
