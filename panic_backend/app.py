from flask import Flask, render_template, request, jsonify, session, send_from_directory
from flask_cors import CORS

# CSV loading imports
import random
import time
import threading
import json
import csv
import os


# Load grounding techniques from CSV file
def load_grounding_techniques(csv_path):
    techniques = []
    if not os.path.exists(csv_path):
        return techniques
    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            steps = row['steps'].split('|') if row['steps'] else []
            durations = [int(x) for x in row['step_durations'].split('|')] if row['step_durations'] else []
            techniques.append({
                'name': row['name'],
                'steps': steps,
                'step_durations': durations,
                'youtube': row['youtube'] if row['youtube'] else None
            })
    return techniques

grounding_techniques = load_grounding_techniques(os.path.join(os.path.dirname(__file__), 'grounding_techniques.csv'))


app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
# Set a secret key for session support
app.secret_key = 'your-very-secret-key-12345'  # Change this to a random, secret value in production


# Soothing sound file (served from root directory)
SOOTHING_SOUND = "when-we-were-free-soothing-piano-and-cello-361038.mp3"

# @app.route('/')
# def home():
#     return render_template('index.html')  # Commented out - template doesn't exist

@app.route('/start_panic', methods=['POST'])
def start_panic():
    selected = random.sample(grounding_techniques, 2)
    session['techniques'] = [i for i in range(len(selected))]
    result = []
    for t in selected:
        result.append({
            "name": t["name"],
            "steps": t["steps"],
            "step_durations": t["step_durations"],
            "youtube": t["youtube"]
        })
    return jsonify({
        'meditation_duration': 60,
        'gap_duration': 10,
        'techniques': result,
        'soothing_sound': SOOTHING_SOUND
    })


# Not needed for new frontend, but kept for API completeness
@app.route('/get_next_technique', methods=['POST'])
def get_next_technique():
    techniques = session.get('techniques', [])
    if techniques:
        t_id = techniques.pop(0)
        session['techniques'] = techniques
        if 0 <= t_id < len(grounding_techniques):
            t = grounding_techniques[t_id]
            return jsonify({'name': t['name'], 'steps': t['steps']})
    return jsonify({'name': None, 'steps': []})

@app.route('/tts', methods=['POST'])
def tts():
    # This is a placeholder for TTS. In production, integrate with a TTS engine.
    text = request.json.get('text', '')
    # Return dummy response
    return jsonify({'audio_url': None, 'text': text})

@app.route('/audio/<filename>')
def serve_audio(filename):
    # Serve audio files from the parent directory
    parent_dir = os.path.dirname(os.path.dirname(__file__))
    return send_from_directory(parent_dir, filename)

if __name__ == '__main__':
    print('🚨 Starting Panic Support Backend...')
    print('📁 Working directory:', os.path.dirname(__file__))
    print('🌐 Server will run on: http://localhost:5003')
    print('📋 Available features: Grounding techniques, Meditation, Memory game')
    print('=' * 50)
    app.run(debug=True, host='127.0.0.1', port=5003)
