#!/usr/bin/env python3
"""
Setup script for MindCare Mental Health Booking System
This script helps you configure the database connection and run the application.
"""

import os
import sys
import subprocess
import mysql.connector
from getpass import getpass

def install_requirements():
    """Install required Python packages"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False

def get_database_config():
    """Get database configuration from user"""
    print("\n📋 Database Configuration")
    print("Please provide your MySQL database details:")
    
    host = input("MySQL Host (default: localhost): ").strip() or "localhost"
    user = input("MySQL Username (default: root): ").strip() or "root"
    password = getpass("MySQL Password: ")
    database = input("Database Name (default: mental_health_booking): ").strip() or "mental_health_booking"
    
    return {
        'host': host,
        'user': user,
        'password': password,
        'database': database
    }

def test_database_connection(config):
    """Test database connection"""
    print("\n🔍 Testing database connection...")
    try:
        connection = mysql.connector.connect(**config)
        connection.close()
        print("✅ Database connection successful!")
        return True
    except mysql.connector.Error as e:
        print(f"❌ Database connection failed: {e}")
        return False

def update_app_config(db_config):
    """Update app.py with database configuration"""
    print("\n📝 Updating application configuration...")
    
    app_file = "app.py"
    if not os.path.exists(app_file):
        print("❌ app.py not found!")
        return False
    
    # Read the current app.py
    with open(app_file, 'r') as f:
        content = f.read()
    
    # Replace the DB_CONFIG section
    new_config = f"""DB_CONFIG = {{
    'host': '{db_config['host']}',
    'user': '{db_config['user']}',
    'password': '{db_config['password']}',
    'database': '{db_config['database']}'
}}"""
    
    # Find and replace the DB_CONFIG section
    import re
    pattern = r"DB_CONFIG = \{[^}]+\}"
    updated_content = re.sub(pattern, new_config, content)
    
    # Write the updated content
    with open(app_file, 'w') as f:
        f.write(updated_content)
    
    print("✅ Application configuration updated!")
    return True

def main():
    """Main setup function"""
    print("🌟 Welcome to MindCare Setup!")
    print("This script will help you set up the Mental Health Booking System.\n")
    
    # Check if we're in the right directory
    if not os.path.exists("app.py"):
        print("❌ Please run this script from the project root directory (where app.py is located)")
        sys.exit(1)
    
    # Step 1: Install requirements
    if not install_requirements():
        print("❌ Setup failed at requirements installation")
        sys.exit(1)
    
    # Step 2: Get database configuration
    db_config = get_database_config()
    
    # Step 3: Test database connection
    if not test_database_connection(db_config):
        print("\n💡 Troubleshooting tips:")
        print("- Make sure MySQL is running")
        print("- Check your username and password")
        print("- Ensure the database exists or create it manually")
        print("- Try running: mysql -u root -p")
        sys.exit(1)
    
    # Step 4: Update app configuration
    if not update_app_config(db_config):
        print("❌ Setup failed at configuration update")
        sys.exit(1)
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Run the application: python app.py")
    print("2. Open your browser: http://localhost:5000")
    print("3. Register a new account or use the sample data")
    print("\n🌟 Enjoy using MindCare!")

if __name__ == "__main__":
    main()
