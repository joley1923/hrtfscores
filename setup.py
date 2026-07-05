#!/usr/bin/env python3
"""
Setup script for AutoContent Studio
"""

import os
import sys
import subprocess
from pathlib import Path


def install_dependencies():
    """Install Python dependencies"""
    print("📦 Installing Python dependencies...")
    
    # Backend dependencies
    backend_req = Path(__file__).parent / "app" / "backend" / "requirements.txt"
    if backend_req.exists():
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(backend_req)], check=True)
    
    # Services dependencies
    services_req = Path(__file__).parent / "app" / "backend" / "services" / "requirements.txt"
    if services_req.exists():
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(services_req)], check=True)
    
    # Frontend dependencies
    print("📦 Installing Streamlit for frontend...")
    subprocess.run([sys.executable, "-m", "pip", "install", "streamlit"], check=True)
    
    print("✅ Dependencies installed!")


def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    
    base_dir = Path(__file__).parent
    directories = [
        base_dir / "assets" / "audio",
        base_dir / "assets" / "media",
        base_dir / "assets" / "videos",
        base_dir / "config",
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
    
    # Create default config if not exists
    config_file = base_dir / "config" / "api_keys.json"
    if not config_file.exists():
        default_config = {
            "elevenlabs": "",
            "shotstack": {
                "production": "",
                "sandbox": ""
            },
            "google_ai_studio": ""
        }
        with open(config_file, "w") as f:
            import json
            json.dump(default_config, f, indent=2)
        print(f"📝 Created default config file at {config_file}")
    
    print("✅ Directories created!")


def main():
    print("🚀 AutoContent Studio Setup")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 9):
        print("❌ Python 3.9 or higher is required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    
    # Create directories
    create_directories()
    
    # Install dependencies
    install_dependencies()
    
    print("\n" + "=" * 50)
    print("✅ Setup complete!")
    print("\nTo run the application:")
    print("  1. Edit config/api_keys.json with your API keys")
    print("  2. Run backend: python app/backend/main.py")
    print("  3. Run frontend: streamlit run app/frontend/app.py")
    print("\nOr use Docker:")
    print("  docker build -t autocontent-studio .")
    print("  docker run -p 8000:8000 -p 8501:8501 autocontent-studio")


if __name__ == "__main__":
    main()
