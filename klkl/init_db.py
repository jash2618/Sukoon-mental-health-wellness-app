#!/usr/bin/env python3
"""
Database initialization script for MindCare
This script creates the database and tables if they don't exist.
"""

import mysql.connector
from app import DB_CONFIG

def create_database():
    """Create the database if it doesn't exist"""
    try:
        # Connect without specifying database
        config = DB_CONFIG.copy()
        database = config.pop('database')
        
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor()
        
        # Create database
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {database}")
        print(f"✅ Database '{database}' created/verified")
        
        cursor.close()
        connection.close()
        return True
        
    except mysql.connector.Error as e:
        print(f"❌ Error creating database: {e}")
        return False

def main():
    """Main initialization function"""
    print("🗄️  Initializing MindCare Database...")
    
    if create_database():
        print("✅ Database initialization completed!")
        print("You can now run: python app.py")
    else:
        print("❌ Database initialization failed!")
        print("Please check your MySQL connection and try again.")

if __name__ == "__main__":
    main()
