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
    'password': 'jaya2006',  # Change this to your MySQL password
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
    """Initialize the database and create tables if they don't exist"""
    connection = get_db_connection()
    if not connection:
        return False

    cursor = connection.cursor()

    try:
        # Create database if it doesn't exist
        cursor.execute("CREATE DATABASE IF NOT EXISTS mental_health_booking")
        cursor.execute("USE mental_health_booking")

        # Create users table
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

        # Create psychologists table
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

        # Create appointments table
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

        # Insert sample psychologists data with 1-hour time slots
        sample_psychologists = [
            {
                'name': 'Dr. Sarah Johnson',
                'specialization': 'Anxiety, Depression, Cognitive Behavioral Therapy',
                'email': 'sarah.johnson@example.com',
                'phone': '+1-555-0101',
                'address': '123 Wellness Street, Suite 200, New York, NY 10001',
                'city': 'New York',
                'consultation_type': 'both',
                'online_availability': '{"monday": ["09:00-10:00", "10:00-11:00", "11:00-12:00", "14:00-15:00", "15:00-16:00", "16:00-17:00"], "tuesday": ["09:00-10:00", "10:00-11:00", "11:00-12:00", "14:00-15:00", "15:00-16:00", "16:00-17:00"], "wednesday": ["09:00-10:00", "10:00-11:00", "11:00-12:00"], "thursday": ["09:00-10:00", "10:00-11:00", "11:00-12:00", "14:00-15:00", "15:00-16:00", "16:00-17:00"], "friday": ["09:00-10:00", "10:00-11:00", "11:00-12:00"]}',
                'offline_availability': '{"monday": ["09:00-10:00", "10:00-11:00", "11:00-12:00", "14:00-15:00", "15:00-16:00", "16:00-17:00"], "tuesday": ["09:00-10:00", "10:00-11:00", "11:00-12:00", "14:00-15:00", "15:00-16:00", "16:00-17:00"], "wednesday": ["09:00-10:00", "10:00-11:00", "11:00-12:00"], "thursday": ["09:00-10:00", "10:00-11:00", "11:00-12:00", "14:00-15:00", "15:00-16:00", "16:00-17:00"], "friday": ["09:00-10:00", "10:00-11:00", "11:00-12:00"]}'
            },
            {
                'name': 'Dr. Michael Chen',
                'specialization': 'Trauma Therapy, PTSD, EMDR',
                'email': 'michael.chen@example.com',
                'phone': '+1-555-0102',
                'address': '456 Healing Avenue, Suite 150, Los Angeles, CA 90210',
                'city': 'Los Angeles',
                'consultation_type': 'offline',
                'online_availability': '{}',
                'offline_availability': '{"monday": ["10:00-11:00", "11:00-12:00", "12:00-13:00", "15:00-16:00", "16:00-17:00", "17:00-18:00"], "tuesday": ["10:00-11:00", "11:00-12:00", "12:00-13:00"], "wednesday": ["10:00-11:00", "11:00-12:00", "12:00-13:00", "15:00-16:00", "16:00-17:00", "17:00-18:00"], "thursday": ["10:00-11:00", "11:00-12:00", "12:00-13:00"], "friday": ["10:00-11:00", "11:00-12:00", "12:00-13:00", "15:00-16:00", "16:00-17:00", "17:00-18:00"]}'
            },
            {
                'name': 'Dr. Emily Rodriguez',
                'specialization': 'Online Therapy, Stress Management, Mindfulness',
                'email': 'emily.rodriguez@example.com',
                'phone': '+1-555-0103',
                'address': '789 Virtual Care Center, Online Platform',
                'city': 'Remote',
                'consultation_type': 'online',
                'online_availability': '{"monday": ["08:00-09:00", "09:00-10:00", "10:00-11:00", "13:00-14:00", "14:00-15:00", "15:00-16:00"], "tuesday": ["08:00-09:00", "09:00-10:00", "10:00-11:00", "13:00-14:00", "14:00-15:00", "15:00-16:00"], "wednesday": ["08:00-09:00", "09:00-10:00", "10:00-11:00", "13:00-14:00", "14:00-15:00", "15:00-16:00"], "thursday": ["08:00-09:00", "09:00-10:00", "10:00-11:00", "13:00-14:00", "14:00-15:00", "15:00-16:00"], "friday": ["08:00-09:00", "09:00-10:00", "10:00-11:00", "13:00-14:00", "14:00-15:00", "15:00-16:00"]}',
                'offline_availability': '{}'
            }
        ]

        # Check if psychologists already exist
        cursor.execute("SELECT COUNT(*) FROM psychologists")
        count = cursor.fetchone()[0]

        if count == 0:
            for psych in sample_psychologists:
                cursor.execute("""
                    INSERT INTO psychologists (name, specialization, email, phone, address, city,
                                            consultation_type, online_availability, offline_availability)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    psych['name'], psych['specialization'], psych['email'], psych['phone'],
                    psych['address'], psych['city'], psych['consultation_type'],
                    psych['online_availability'], psych['offline_availability']
                ))

        # Create a demo user if none exists
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]

        if user_count == 0:
            demo_password = generate_password_hash('demo123')
            cursor.execute("""
                INSERT INTO users (username, email, password_hash, full_name, phone)
                VALUES (%s, %s, %s, %s, %s)
            """, ('demo_user', 'demo@example.com', demo_password, 'Demo User', '+1-555-0000'))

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
    return render_template('index_sukoon.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        connection = get_db_connection()
        if connection:
            cursor = connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            user = cursor.fetchone()

            if user and check_password_hash(user['password_hash'], password):
                flash('Login successful!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password', 'error')

            cursor.close()
            connection.close()

    return render_template('login_sukoon.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        full_name = request.form['full_name']
        phone = request.form.get('phone', '')

        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            try:
                password_hash = generate_password_hash(password)
                cursor.execute("""
                    INSERT INTO users (username, email, password_hash, full_name, phone)
                    VALUES (%s, %s, %s, %s, %s)
                """, (username, email, password_hash, full_name, phone))
                connection.commit()
                flash('Registration successful! Please login.', 'success')
                return redirect(url_for('login'))
            except mysql.connector.Error as err:
                flash('Username or email already exists', 'error')
            finally:
                cursor.close()
                connection.close()

    return render_template('register_sukoon.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard_sukoon.html')

@app.route('/book_online')
def book_online():
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT * FROM psychologists
            WHERE consultation_type IN ('online', 'both')
        """)
        psychologists = cursor.fetchall()
        cursor.close()
        connection.close()
        return render_template('book_online_sukoon.html', psychologists=psychologists)
    return render_template('book_online_sukoon.html', psychologists=[])

@app.route('/book_offline')
def book_offline():
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT * FROM psychologists
            WHERE consultation_type IN ('offline', 'both')
        """)
        psychologists = cursor.fetchall()
        cursor.close()
        connection.close()
        return render_template('book_offline_sukoon.html', psychologists=psychologists)
    return render_template('book_offline_sukoon.html', psychologists=[])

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
            # Extract start time from time range (e.g., "13:00-16:00" -> "13:00")
            time_slot = data['appointment_time']
            if '-' in time_slot:
                start_time = time_slot.split('-')[0].strip()
            else:
                start_time = time_slot

            # For demo purposes, using user_id = 1 (you should implement proper session management)
            cursor.execute("""
                INSERT INTO appointments (user_id, psychologist_id, appointment_type,
                                       appointment_date, appointment_time, notes)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                1,  # This should be the actual logged-in user's ID
                data['psychologist_id'],
                data['appointment_type'],
                data['appointment_date'],
                start_time,
                data.get('notes', '')
            ))
            connection.commit()
            return jsonify({'success': True, 'message': 'Appointment booked successfully!'})
        except mysql.connector.Error as err:
            return jsonify({'success': False, 'message': f'Error booking appointment: {err}'})
        finally:
            cursor.close()
            connection.close()

    return jsonify({'success': False, 'message': 'Database connection error'})

if __name__ == '__main__':
    # Initialize database on startup
    init_database()
    app.run(debug=True, host='0.0.0.0', port=5005)
