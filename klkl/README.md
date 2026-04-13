# MindCare - Mental Health Booking System

A beautiful, ethereal-themed web application for booking mental health appointments with psychologists. Users can book both online and offline sessions with qualified professionals.

## Features

- **Beautiful Ethereal Design**: Dreamy background with animated clouds, stars, and bubbles
- **Dual Booking System**: Book both online and offline appointments
- **User Authentication**: Secure registration and login system
- **Psychologist Profiles**: Detailed information about each psychologist
- **Availability Management**: Real-time availability checking and booking
- **Responsive Design**: Works perfectly on desktop and mobile devices
- **Interactive UI**: Smooth animations and user-friendly interface

## Technology Stack

- **Backend**: Python Flask
- **Database**: MySQL
- **Frontend**: HTML5, CSS3, JavaScript
- **Styling**: Custom CSS with animations and gradients
- **Icons**: Font Awesome

## Installation & Setup

### Prerequisites

- Python 3.7 or higher
- MySQL Server
- pip (Python package installer)

### Step 1: Clone or Download the Project

```bash
# If using git
git clone <repository-url>
cd klkl

# Or simply download and extract the project files
```

### Step 2: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Setup MySQL Database

1. **Install MySQL Server** (if not already installed):
   - Windows: Download from [MySQL Official Website](https://dev.mysql.com/downloads/mysql/)
   - macOS: `brew install mysql` or download from MySQL website
   - Linux: `sudo apt-get install mysql-server` (Ubuntu/Debian)

2. **Start MySQL Service**:
   ```bash
   # Windows: Start MySQL service from Services
   # macOS: brew services start mysql
   # Linux: sudo systemctl start mysql
   ```

3. **Create Database User** (optional, or use root):
   ```sql
   CREATE USER 'mindcare_user'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON *.* TO 'mindcare_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

### Step 4: Configure Database Connection

Edit the `app.py` file and update the database configuration:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  # or 'mindcare_user'
    'password': 'your_mysql_password',  # Change this to your MySQL password
    'database': 'mental_health_booking'
}
```

### Step 5: Run the Application

```bash
python app.py
```

The application will:
- Automatically create the database and tables
- Insert sample psychologist data
- Start the Flask development server

### Step 6: Access the Application

Open your web browser and navigate to:
```
http://localhost:5000
```

## Database Schema

The application automatically creates the following tables:

### Users Table
- `id`: Primary key
- `username`: Unique username
- `email`: Unique email address
- `password_hash`: Encrypted password
- `full_name`: User's full name
- `phone`: Phone number (optional)
- `created_at`: Registration timestamp

### Psychologists Table
- `id`: Primary key
- `name`: Psychologist's name
- `specialization`: Areas of expertise
- `email`: Contact email
- `phone`: Contact phone
- `address`: Physical address
- `city`: City location
- `consultation_type`: 'online', 'offline', or 'both'
- `online_availability`: JSON string with online availability
- `offline_availability`: JSON string with offline availability
- `created_at`: Registration timestamp

### Appointments Table
- `id`: Primary key
- `user_id`: Foreign key to users table
- `psychologist_id`: Foreign key to psychologists table
- `appointment_type`: 'online' or 'offline'
- `appointment_date`: Date of appointment
- `appointment_time`: Time of appointment
- `status`: 'scheduled', 'completed', or 'cancelled'
- `notes`: Additional notes
- `created_at`: Booking timestamp

## Usage Guide

### For Users

1. **Registration**: Create an account with your details
2. **Login**: Sign in to access the booking system
3. **Choose Booking Type**:
   - **Online Booking**: Select from psychologists offering online sessions
   - **Offline Booking**: Choose from psychologists with physical locations
4. **Select Psychologist**: View profiles and specializations
5. **Check Availability**: See available time slots
6. **Book Appointment**: Choose date, time, and add notes
7. **Confirmation**: Receive confirmation of your booking

### For Administrators

1. **Add Psychologists**: Insert new psychologist records directly into the database
2. **Update Availability**: Modify availability JSON in the psychologists table
3. **View Bookings**: Check appointments in the appointments table

## Sample Data

The application comes with 3 sample psychologists:

1. **Dr. Sarah Johnson** - Anxiety, Depression, CBT (Both online/offline)
2. **Dr. Michael Chen** - Trauma Therapy, PTSD, EMDR (Offline only)
3. **Dr. Emily Rodriguez** - Online Therapy, Stress Management (Online only)

## Customization

### Adding New Psychologists

To add new psychologists, insert records into the `psychologists` table:

```sql
INSERT INTO psychologists (name, specialization, email, phone, address, city, consultation_type, online_availability, offline_availability) 
VALUES ('Dr. New Psychologist', 'Specialization', 'email@example.com', 'phone', 'address', 'city', 'both', '{"monday": ["09:00-12:00"]}', '{"monday": ["09:00-12:00"]}');
```

### Modifying Availability

Update the availability JSON strings:

```sql
UPDATE psychologists 
SET online_availability = '{"monday": ["09:00-12:00", "14:00-17:00"], "tuesday": ["09:00-12:00"]}' 
WHERE id = 1;
```

### Styling Customization

- Edit `static/css/style.css` to modify colors, fonts, and animations
- The ethereal theme uses gradients and pastel colors
- Cloud animations can be adjusted in the `.cloud` classes
- Star and bubble animations are in their respective classes

## Troubleshooting

### Common Issues

1. **Database Connection Error**:
   - Verify MySQL is running
   - Check username/password in DB_CONFIG
   - Ensure database exists

2. **Port Already in Use**:
   - Change port in `app.py`: `app.run(port=5001)`
   - Or kill process using port 5000

3. **Module Not Found**:
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version compatibility

4. **CSS/JS Not Loading**:
   - Check file paths in templates
   - Ensure static folder structure is correct

### Getting Help

If you encounter issues:
1. Check the console for error messages
2. Verify all dependencies are installed
3. Ensure MySQL is running and accessible
4. Check file permissions

## Security Notes

- Change the secret key in `app.py` for production
- Use environment variables for database credentials
- Implement proper session management
- Add CSRF protection for production use
- Use HTTPS in production

## License

This project is created for educational purposes. Feel free to modify and use as needed.

## Support

For support or questions, please check the troubleshooting section or create an issue in the project repository.
