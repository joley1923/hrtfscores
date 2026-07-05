#!/usr/bin/env python3
"""
Test script for AutoContent Studio
Tests all major components
"""

import sys
import os
from pathlib import Path

# Add paths
sys.path.insert(0, str(Path(__file__).parent / "app" / "backend"))
sys.path.insert(0, str(Path(__file__).parent / "app" / "backend" / "services"))


def test_imports():
    """Test that all modules can be imported"""
    print("🧪 Testing imports...")
    
    try:
        from main import app
        print("  ✅ Backend main module")
    except Exception as e:
        print(f"  ❌ Backend main module: {e}")
        return False
    
    try:
        from services.script_generator import ScriptGenerator
        print("  ✅ Script Generator")
    except Exception as e:
        print(f"  ❌ Script Generator: {e}")
        return False
    
    try:
        from services.tts_service import TTSService
        print("  ✅ TTS Service")
    except Exception as e:
        print(f"  ❌ TTS Service: {e}")
        return False
    
    try:
        from services.media_sourcer import MediaSourcer
        print("  ✅ Media Sourcer")
    except Exception as e:
        print(f"  ❌ Media Sourcer: {e}")
        return False
    
    try:
        from services.video_editor import VideoEditor
        print("  ✅ Video Editor")
    except Exception as e:
        print(f"  ❌ Video Editor: {e}")
        return False
    
    return True


def test_script_generation():
    """Test script generation"""
    print("\n🧪 Testing script generation...")
    
    try:
        from services.script_generator import ScriptGenerator
        
        script = ScriptGenerator.generate_script(
            idea="Haaland's hat-trick vs Manchester United",
            tone="broadcast",
            content_type="Football",
            subniche="Match Analysis",
            duration_minutes=1.0
        )
        
        if script and "script" in script:
            print(f"  ✅ Script generated ({len(script['script'])} characters)")
            print(f"     Estimated duration: {script['estimated_duration_seconds']:.1f}s")
            return True
        else:
            print(f"  ❌ Script generation failed: {script}")
            return False
            
    except Exception as e:
        print(f"  ❌ Script generation error: {e}")
        return False


def test_media_sourcing():
    """Test media sourcing"""
    print("\n🧪 Testing media sourcing...")
    
    try:
        from services.media_sourcer import MediaSourcer
        
        # Test image search
        images = MediaSourcer.search(
            query="Haaland goals",
            content_type="Football",
            subniche="Highlights",
            media_type="image",
            max_results=3
        )
        
        print(f"  ✅ Found {len(images)} images")
        for i, img in enumerate(images[:2], 1):
            print(f"     {i}. {img.get('url', 'N/A')[:60]}...")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Media sourcing error: {e}")
        return False


def test_timeline_building():
    """Test video timeline building"""
    print("\n🧪 Testing timeline building...")
    
    try:
        from services.video_editor import VideoEditor
        
        script = "This is a test. It has two sentences."
        audio_path = "https://example.com/audio.mp3"
        media_paths = [
            "https://example.com/image1.jpg",
            "https://example.com/image2.jpg"
        ]
        
        timeline = VideoEditor._build_timeline(
            script=script,
            audio_path=audio_path,
            media_paths=media_paths,
            total_duration=6.0,
            caption_style="instagram"
        )
        
        if timeline and "tracks" in timeline:
            print(f"  ✅ Timeline built with {len(timeline['tracks'])} tracks")
            return True
        else:
            print(f"  ❌ Timeline building failed")
            return False
            
    except Exception as e:
        print(f"  ❌ Timeline building error: {e}")
        return False


def test_api_keys():
    """Test that API keys are configured"""
    print("\n🧪 Testing API keys configuration...")
    
    config_path = Path(__file__).parent / "config" / "api_keys.json"
    
    if not config_path.exists():
        print(f"  ❌ Config file not found: {config_path}")
        return False
    
    import json
    with open(config_path, "r") as f:
        config = json.load(f)
    
    keys_found = []
    if config.get("elevenlabs"):
        keys_found.append("ElevenLabs")
    if config.get("shotstack", {}).get("production"):
        keys_found.append("Shotstack")
    if config.get("google_ai_studio"):
        keys_found.append("Google AI Studio")
    
    if keys_found:
        print(f"  ✅ Found API keys for: {', '.join(keys_found)}")
    else:
        print(f"  ⚠️  No API keys configured (using mock data)")
    
    return True


def main():
    print("🚀 AutoContent Studio - Test Suite")
    print("=" * 50)
    
    results = []
    
    # Run tests
    results.append(("Imports", test_imports()))
    results.append(("API Keys", test_api_keys()))
    results.append(("Script Generation", test_script_generation()))
    results.append(("Media Sourcing", test_media_sourcing()))
    results.append(("Timeline Building", test_timeline_building()))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status}: {name}")
    
    print("=" * 50)
    print(f"🎯 {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✅ All tests passed! The app is ready to use.")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
