# 🤖 Chatbot Backend Setup Guide

## 📋 Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd chatbot_backend
pip install -r requirements.txt
```

### 2. Start the Backend Server
```bash
# Option 1: Using the startup script (recommended)
python start_backend.py

# Option 2: Direct execution
cd chatbot_backend
python app.py
```

### 3. Open the Website
- Open `home.html` in your browser
- Click the robot icon in the bottom-right corner
- The chatbot will connect to the backend automatically

## 🔧 Backend Features

### Available Assessments:
1. **PHQ-9 (Depression Screening)** - 9 questions
2. **GAD-7 (Anxiety Screening)** - 7 questions  
3. **SWLS (Life Satisfaction)** - 5 questions

### API Endpoints:
- `GET /get_node?node=start` - Get initial assessment options
- `GET /get_node?node={question_id}&value={answer}` - Submit answer and get next question
- `GET /get_node?node=end_{assessment}` - Get assessment results

## 📁 File Structure
```
chatbot_backend/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── questions.json         # Assessment questions
├── recommendation.json    # Personalized recommendations
└── models/               # ML models directory
    ├── phq9_model (1).pkl
    ├── gad7_model.pkl
    └── swls_model.pkl
```

## 🎯 How It Works

1. **User clicks chatbot button** → Frontend calls `/get_node?node=start`
2. **User selects assessment** → Frontend calls `/get_node?node={assessment}_q1`
3. **User answers questions** → Frontend calls `/get_node?node={question}&value={answer}`
4. **Assessment completes** → Backend calculates scores using ML models
5. **Results displayed** → Personalized recommendations shown to user

## 🔍 Troubleshooting

### Backend won't start:
- Check if Python is installed: `python --version`
- Install dependencies: `pip install -r requirements.txt`
- Check if port 5000 is available

### Frontend can't connect:
- Ensure backend is running on http://localhost:5000
- Check browser console for errors
- Verify CORS is enabled in backend

### ML models not found:
- Ensure all .pkl files are in the `models/` directory
- Check file permissions

## 🌐 Production Deployment

For production, consider:
- Using a WSGI server like Gunicorn
- Setting up proper CORS policies
- Using environment variables for configuration
- Adding authentication and rate limiting

## 📞 Support

If you encounter issues:
1. Check the console for error messages
2. Verify all files are in the correct locations
3. Ensure Python dependencies are installed
4. Check that the backend server is running

## 🎉 Success!

Once everything is running:
- The chatbot will show assessment options
- Users can complete mental health assessments
- Personalized recommendations will be provided
- All interactions are handled by the ML-powered backend
