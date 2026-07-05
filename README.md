# 🎬 AutoContent Studio

**Turn your ideas into publish-ready content in minutes!**

AutoContent Studio is an end-to-end AI-powered content creation platform that automates the entire workflow from idea to finished video, ready for publishing on social media platforms.

## ✨ Features

- **📝 Idea to Script**: Generate professional scripts from your ideas with customizable tones (broadcast, sarcastic, storytelling, etc.)
- **🎤 Text-to-Speech**: Convert scripts to human-like voiceovers with speed control (0.8x–1.5x)
- **🖼️ Media Sourcing**: Automatically find and download real, high-quality images and videos from official sources
- **✂️ Auto-Editing**: Intelligently arrange media to match script timing (3–4 seconds per media item)
- **📝 Captioning**: Add Instagram-style captions with highlighting
- **🏷️ Metadata Generation**: Auto-generate titles, descriptions, and hashtags
- **📦 Export**: Download finished videos ready for upload

## 📁 Content Types Supported

- **Football**: Match Analysis, Player Review, Highlights, Transfers, Injuries, Tactics, News
- **Business**: Startups, Market Trends, Company News, Entrepreneurship, Investing, IPOs
- **Money & Finance**: Stock Analysis, Crypto, Real Estate, Personal Finance, Trading, Economy
- **Stories & Narratives**: True Crime, Motivational, Biography, Documentary, History, Mystery
- **Technology**: AI, Gadgets, Software, Cybersecurity, Innovation, Reviews
- **Entertainment**: Movies, Music, Celebrities, TV Shows, Gaming, Streaming
- **Lifestyle**: Travel, Fashion, Food, Fitness, Health, Relationships
- **Custom**: Add your own content type and subniche

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | FastAPI (Python) |
| Frontend | Streamlit |
| Script Generation | Google AI Studio (Gemini) |
| Text-to-Speech | ElevenLabs |
| Video Editing | Shotstack |
| Media Sourcing | Custom Web Scraper + Search APIs |
| Storage | Local (temporary) |

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- pip
- Git

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/joley1923/hrtfscores.git
   cd hrtfscores
   ```

2. **Set up API keys**:
   Edit `config/api_keys.json` with your API keys:
   ```json
   {
     "elevenlabs": "YOUR_ELEVENLABS_API_KEY",
     "shotstack": {
       "production": "YOUR_SHOTSTACK_PRODUCTION_KEY",
       "sandbox": "YOUR_SHOTSTACK_SANDBOX_KEY"
     },
     "google_ai_studio": "YOUR_GOOGLE_AI_STUDIO_API_KEY"
   }
   ```

3. **Install dependencies**:
   ```bash
   cd app/backend
   pip install -r requirements.txt
   ```

4. **Run the backend**:
   ```bash
   python main.py
   ```

5. **Run the frontend** (in a new terminal):
   ```bash
   cd app/frontend
   pip install streamlit
   streamlit run app.py
   ```

6. **Access the app**:
   Open your browser and go to `http://localhost:8501`

## 📡 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/generate-script` | POST | Generate a script from an idea |
| `/text-to-speech` | POST | Convert text to speech |
| `/search-media` | POST | Search for images/videos |
| `/create-video` | POST | Create a full video |

## 🎯 Workflow

1. **Enter Idea**: Describe what you want to create
2. **Select Settings**: Choose content type, subniche, tone, voice, speed, and duration
3. **Generate Script**: AI creates a professional script
4. **Edit Script** (optional): Manually refine the script
5. **Generate Voiceover**: Convert script to speech with your chosen voice and speed
6. **Source Media**: Automatically find relevant images and videos
7. **Create Video**: Combine everything into a finished video with captions
8. **Download & Publish**: Get your video and metadata ready for upload

## 📦 Project Structure

```
hrtfscores/
├── app/
│   ├── backend/
│   │   ├── main.py           # FastAPI server
│   │   ├── requirements.txt  # Python dependencies
│   │   └── services/         # Service modules
│   └── frontend/
│       └── app.py            # Streamlit UI
├── config/
│   └── api_keys.json         # API configuration
├── assets/                   # Temporary media storage
└── README.md
```

## 🔧 Configuration

### Content Types
Edit the `CONTENT_TYPES` dictionary in `app/frontend/app.py` to add or modify content categories and subniches.

### Tonnes
Edit the `TONES` list in `app/frontend/app.py` to add or modify script tones.

### Voices
Edit the `VOICES` dictionary in `app/frontend/app.py` to add or modify ElevenLabs voice options.

### Caption Styles
Edit the `CAPTION_STYLES` list in `app/frontend/app.py` to add or modify caption styles.

## 🎨 Customization

### Adding New Content Types
1. Add to `CONTENT_TYPES` in `app/frontend/app.py`
2. The system will automatically adapt script generation

### Adding New Voices
1. Get the voice ID from ElevenLabs
2. Add to `VOICES` dictionary in `app/frontend/app.py`

### Custom Media Sources
Modify the `MediaSourcer` class in `app/backend/main.py` to add custom media sources.

## 📝 License

This project is proprietary. All rights reserved.

## 🤝 Contributing

Contributions are welcome! Please open an issue or submit a pull request.

## 🙏 Acknowledgments

- [ElevenLabs](https://elevenlabs.io/) for text-to-speech
- [Shotstack](https://shotstack.io/) for video editing
- [Google AI Studio](https://aistudio.google.com/) for script generation
- [Streamlit](https://streamlit.io/) for the frontend
- [FastAPI](https://fastapi.tiangolo.com/) for the backend

## 📞 Support

For issues or questions, please open a GitHub issue.

---

**Built with ❤️ for content creators everywhere!**
