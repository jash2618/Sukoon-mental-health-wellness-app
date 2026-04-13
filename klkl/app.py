from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import mysql.connector
from datetime import datetime, timedelta
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'jaya2006',
    'database': 'mental_health_booking'
}

def get_db_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except mysql.connector.Error as err:
        print(f"Error connecting to MySQL: {err}")
        return None

def init_database():
    connection = get_db_connection()
    if not connection:
        return False
    
    cursor = connection.cursor()
    
    try:
        cursor.execute("CREATE DATABASE IF NOT EXISTS mental_health_booking")
        cursor.execute("USE mental_health_booking")
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                full_name VARCHAR(100) NOT NULL,
                phone VARCHAR(20),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS psychologists (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                specialization VARCHAR(200),
                email VARCHAR(100),
                phone VARCHAR(20),
                address TEXT,
                city VARCHAR(50),
                consultation_type ENUM('online', 'offline', 'both') DEFAULT 'both',
                online_availability JSON,
                offline_availability JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                psychologist_id INT NOT NULL,
                appointment_type ENUM('online', 'offline') NOT NULL,
                appointment_date DATE NOT NULL,
                appointment_time TIME NOT NULL,
                status ENUM('scheduled', 'completed', 'cancelled') DEFAULT 'scheduled',
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (psychologist_id) REFERENCES psychologists(id)
            )
        """)
        
        cursor.execute("SELECT COUNT(*) FROM psychologists")
        count = cursor.fetchone()[0]
        
        if count == 0:
            sample_psychologists = [
                {
                    'name': 'Dr. Sarah Johnson',
                    'specialization': 'Anxiety, Depression',
                    'email': 'sarah@example.com',
                    'phone': '+1-555-0101',
                    'city': 'New York',
                    'consultation_type': 'both',
                    'online_availability': '{"monday": ["09:00", "10:00"], "wednesday": ["14:00", "15:00"]}',
                    'offline_availability': '{"tuesday": ["11:00", "12:00"]}'
                },
                {
                    'name': 'Dr. Michael Chen',
                    'specialization': 'Trauma, PTSD',
                    'email': 'michael@example.com',
                    'phone': '+1-555-0102',
                    'city': 'Los Angeles',
                    'consultation_type': 'offline',
                    'online_availability': '{}',
                    'offline_availability': '{"monday": ["10:00", "11:00"], "friday": ["15:00"]}'
                }
            ]
            for psych in sample_psychologists:
                cursor.execute("""
                    INSERT INTO psychologists (name, specialization, email, phone, city, 
                                            consultation_type, online_availability, offline_availability)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (psych['name'], psych['specialization'], psych['email'], psych['phone'], 
                      psych['city'], psych['consultation_type'], psych['online_availability'], psych['offline_availability']))
        
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        
        if user_count == 0:
            demo_password = generate_password_hash('demo123')
            cursor.execute("""
                INSERT INTO users (username, email, password_hash, full_name)
                VALUES (%s, %s, %s, %s)
            """, ('demo', 'demo@example.com', demo_password, 'Demo User'))
        
        connection.commit()
        print("Database initialized successfully!")
        return True
        
    except mysql.connector.Error as err:
        print(f"Error initializing database: {err}")
        return False
    finally:
        cursor.close()
        connection.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/book_online')
def book_online():
    psychologists = []
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM psychologists WHERE consultation_type IN ('online', 'both')")
        psychologists = cursor.fetchall()
        cursor.close()
        connection.close()
    return render_template('book_online.html', psychologists=psychologists)

@app.route('/book_offline')
def book_offline():
    psychologists = []
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM psychologists WHERE consultation_type IN ('offline', 'both')")
        psychologists = cursor.fetchall()
        cursor.close()
        connection.close()
    return render_template('book_offline.html', psychologists=psychologists)

@app.route('/get_availability/<int:psychologist_id>')
def get_availability(psychologist_id):
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT online_availability, offline_availability FROM psychologists WHERE id = %s", (psychologist_id,))
        result = cursor.fetchone()
        cursor.close()
        connection.close()
        
        if result:
            return jsonify({
                'online': result['online_availability'],
                'offline': result['offline_availability']
            })
    return jsonify({'error': 'Psychologist not found'})

@app.route('/book_appointment', methods=['POST'])
def book_appointment():
    data = request.get_json()
    
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor()
        try:
            time_slot = data['appointment_time']
            if '-' in time_slot:
                start_time = time_slot.split('-')[0].strip() + ':00'
            else:
                start_time = time_slot + ':00'
            
            cursor.execute("""
                INSERT INTO appointments (user_id, psychologist_id, appointment_type, 
                                       appointment_date, appointment_time, notes)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (1, data['psychologist_id'], data['appointment_type'], 
                  data['appointment_date'], start_time, data.get('notes', '')))
            connection.commit()
            return jsonify({'success': True, 'message': 'Booked!'})
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)})
        finally:
            cursor.close()
            connection.close()
    return jsonify({'success': False, 'message': 'DB error'})

@app.route('/login', methods=['GET', 'POST'])
def login():
    return 'Login page (static)'
    
@app.route('/register', methods=['GET', 'POST'])
def register():
    return 'Register page (static)'

@app.route('/dashboard')
def dashboard():
    return 'Dashboard page (static)'

if __name__ == '__main__':
    init_database()
    app.run(debug=True, host='0.0.0.0', port=5005)

