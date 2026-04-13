#!/usr/bin/env python3
"""
Test script for the panic backend
Run this to test if the backend is working correctly
"""

import requests
import json
import time

def test_panic_backend():
    base_url = 'http://localhost:5003'

    print("🧪 Testing Panic Backend...")
    print("=" * 40)

    try:
        # Test 1: Check if server is running
        print("1. Testing server connectivity...")
        response = requests.get(base_url, timeout=5)
        print(f"   ✅ Server is running (Status: {response.status_code})")

        # Test 2: Test panic endpoint
        print("2. Testing panic session endpoint...")
        response = requests.post(f'{base_url}/start_panic', timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("   ✅ Panic session started successfully")
            print(f"   📊 Meditation duration: {data.get('meditation_duration')}s")
            print(f"   🎵 Audio file: {data.get('soothing_sound')}")
            print(f"   🌱 Techniques loaded: {len(data.get('techniques', []))}")

            # Test 3: Check YouTube URLs in techniques
            print("3. Testing YouTube video URLs...")
            techniques = data.get('techniques', [])
            youtube_count = 0
            for i, technique in enumerate(techniques):
                if technique.get('youtube'):
                    youtube_count += 1
                    print(f"   📺 Technique {i+1}: {technique['name']}")
                    print(f"      YouTube URL: {technique['youtube']}")
            print(f"   ✅ Found {youtube_count} YouTube videos")
        else:
            print(f"   ❌ Failed to start panic session (Status: {response.status_code})")

        # Test 4: Test audio file serving
        print("3. Testing audio file serving...")
        audio_file = data.get('soothing_sound', 'when-we-were-free-soothing-piano-and-cello-361038.mp3')
        response = requests.get(f'{base_url}/audio/{audio_file}', timeout=5)
        if response.status_code == 200:
            print(f"   ✅ Audio file served successfully ({len(response.content)} bytes)")
        else:
            print(f"   ❌ Failed to serve audio file (Status: {response.status_code})")

        print("=" * 40)
        print("🎉 All tests completed!")

        print("\n📋 Next Steps:")
        print("1. Open panic.html in your browser")
        print("2. Click 'Start Panic Support Session'")
        print("3. YouTube videos should now play properly")
        print("4. Use the 'Continue' button after watching each video")

    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend server")
        print("💡 Make sure the backend is running: python start_panic_backend.py")
    except requests.exceptions.Timeout:
        print("❌ Request timed out")
        print("💡 Check if the backend server is responding")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    test_panic_backend()
