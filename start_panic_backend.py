#!/usr/bin/env python3
"""
Startup script for the panic support backend
Run this to start the Flask server for panic support
"""

import os
import sys
import subprocess

def main():
    # Change to the panic_backend directory
    backend_dir = os.path.join(os.path.dirname(__file__), 'panic_backend')
    os.chdir(backend_dir)
    
    print("🚨 Starting Panic Support Backend Server...")
    print("📁 Working directory:", os.getcwd())
    print("🌐 Server will run on: http://localhost:5003")
    print("📋 Available features: Grounding techniques, Meditation, Memory game")
    print("=" * 50)
    
    try:
        # Install dependencies first
        print("📦 Installing/updating dependencies...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], check=True)
        print("✅ Dependencies ready")
        
        # Run the Flask app
        print("🚀 Starting Flask server...")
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
