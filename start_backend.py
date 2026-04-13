#!/usr/bin/env python3
"""
Startup script for the chatbot backend
Run this to start the Flask server
"""

import os
import sys
import subprocess

def main():
    # Change to the chatbot_backend directory
    backend_dir = os.path.join(os.path.dirname(__file__), 'chatbot_backend')
    os.chdir(backend_dir)
    
    print("🚀 Starting Chatbot Backend Server...")
    print("📁 Working directory:", os.getcwd())
    print("🌐 Server will run on: http://localhost:5000")
    print("📋 Available assessments: PHQ-9, GAD-7, SWLS")
    print("=" * 50)
    
    try:
        # Run the Flask app
        subprocess.run([sys.executable, 'app.py'], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting server: {e}")
        print("💡 Make sure you have installed the requirements:")
        print("   pip install -r requirements.txt")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()
