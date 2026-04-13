#!/usr/bin/env python3
"""
Quick start script for MindCare
This script initializes the database and starts the Flask application.
"""

import os
import sys
import subprocess

def check_requirements():
    """Check if requirements are installed"""
    try:
        import flask
        import mysql.connector
        return True
    except ImportError:
        return False

def install_requirements():
    """Install requirements if not already installed"""
    print("📦 Installing requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        return True
    except subprocess.CalledProcessError:
        return False

def main():
    """Main function"""
    print("🌟 Starting MindCare Mental Health Booking System...")
    
    # Check if requirements are installed
    if not check_requirements():
        print("📦 Requirements not found. Installing...")
        if not install_requirements():
            print("❌ Failed to install requirements")
            sys.exit(1)
    
    # Initialize database
    print("🗄️  Initializing database...")
    try:
        from app import init_database
        if init_database():
            print("✅ Database initialized successfully!")
        else:
            print("❌ Database initialization failed!")
            print("Please check your MySQL connection and configuration.")
            sys.exit(1)
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        sys.exit(1)
    
    # Start the application
    print("🚀 Starting Flask application...")
    print("📱 Open your browser and go to: http://localhost:5005")
    print("⏹️  Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5005)
    except KeyboardInterrupt:
        print("\n👋 Goodbye! Thanks for using MindCare!")
    except Exception as e:
        print(f"❌ Error starting application: {e}")

if __name__ == "__main__":
    main()

