"""
Face Authentication Attendance System - Web Application
Flask-based web interface with REST API endpoints
"""

from flask import Flask, render_template, request, jsonify, Response, send_from_directory
from flask_cors import CORS
import cv2
import numpy as np
import base64
import json
from pathlib import Path
import sys
from datetime import datetime
import io
from PIL import Image

# Add src directory to path
sys.path.append(str(Path(__file__).parent / 'src'))

from src.face_detector import FaceDetector
from src.face_recognizer import FaceRecognizer
from src.liveness_detector import LivenessDetector
from src.attendance_manager import AttendanceManager
from src.utils import generate_user_id, get_timestamp

app = Flask(__name__)
CORS(app)

# Initialize system components
face_detector = FaceDetector(model="hog")
face_recognizer = FaceRecognizer(
    embeddings_dir="data/embeddings",
    threshold=0.6
)
liveness_detector = LivenessDetector()
attendance_manager = AttendanceManager(
    users_dir="data/users",
    attendance_dir="data/attendance"
)


@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'timestamp': get_timestamp()
    })


@app.route('/api/register', methods=['POST'])
def register_user():
    """
    Register a new user
    Expects: {name, user_id (optional), email (optional), department (optional), image (base64)}
    """
    try:
        data = request.json
        name = data.get('name', '').strip()
        user_id = data.get('user_id', '').strip()
        email = data.get('email', '').strip()
        department = data.get('department', '').strip()
        image_data = data.get('image', '')
        
        if not name:
            return jsonify({'success': False, 'error': 'Name is required'}), 400
        
        # Auto-generate user_id if not provided
        if not user_id:
            user_id = generate_user_id(name)
        
        # Check if user exists
        if attendance_manager.get_user_profile(user_id):
            return jsonify({'success': False, 'error': f'User ID {user_id} already exists'}), 400
        
        # Decode image
        if not image_data:
            return jsonify({'success': False, 'error': 'Image is required'}), 400
        
        # Remove data URL prefix if present
        if ',' in image_data:
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        frame = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        
        # Detect face
        faces = face_detector.detect_faces(frame)
        if not faces:
            return jsonify({'success': False, 'error': 'No face detected in image'}), 400
        
        if len(faces) > 1:
            return jsonify({'success': False, 'error': 'Multiple faces detected. Please ensure only one face is visible'}), 400
        
        # Get face embedding
        face_location = faces[0]
        embedding = face_recognizer.get_face_embedding(frame, face_location)
        
        if embedding is None:
            return jsonify({'success': False, 'error': 'Failed to generate face embedding'}), 500
        
        # Create user profile
        user_profile = {
            'user_id': user_id,
            'name': name,
            'email': email,
            'department': department,
            'registered_at': get_timestamp(),
            'total_days': 0
        }
        
        # Save user profile
        if not attendance_manager.create_user_profile(user_profile):
            return jsonify({'success': False, 'error': 'Failed to create user profile'}), 500
        
        # Save face embedding
        if not face_recognizer.save_embedding(user_id, embedding):
            return jsonify({'success': False, 'error': 'Failed to save face embedding'}), 500
        
        return jsonify({
            'success': True,
            'user_id': user_id,
            'name': name,
            'message': f'User {name} registered successfully!'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/authenticate', methods=['POST'])
def authenticate_user():
    """
    Authenticate a user and mark attendance
    Expects: {image (base64), action (punch_in/punch_out)}
    """
    try:
        data = request.json
        image_data = data.get('image', '')
        action = data.get('action', 'punch_in')
        
        if not image_data:
            return jsonify({'success': False, 'error': 'Image is required'}), 400
        
        # Decode image
        if ',' in image_data:
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        frame = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        
        # Detect face
        faces = face_detector.detect_faces(frame)
        if not faces:
            return jsonify({'success': False, 'error': 'No face detected'}), 400
        
        if len(faces) > 1:
            return jsonify({'success': False, 'error': 'Multiple faces detected'}), 400
        
        # Recognize face
        face_location = faces[0]
        user_id, confidence = face_recognizer.recognize_face(frame, face_location)
        
        if user_id == "Unknown":
            return jsonify({'success': False, 'error': 'Face not recognized. Please register first'}), 404
        
        # Get user profile
        user_profile = attendance_manager.get_user_profile(user_id)
        if not user_profile:
            return jsonify({'success': False, 'error': 'User profile not found'}), 404
        
        # Mark attendance
        timestamp = get_timestamp()
        
        if action == 'punch_in':
            success = attendance_manager.mark_punch_in(user_id, timestamp)
            action_text = 'Punched In'
        else:
            success = attendance_manager.mark_punch_out(user_id, timestamp)
            action_text = 'Punched Out'
        
        if not success:
            return jsonify({
                'success': False,
                'error': f'Already {action_text.lower()} today or invalid action'
            }), 400
        
        return jsonify({
            'success': True,
            'user_id': user_id,
            'name': user_profile['name'],
            'action': action_text,
            'confidence': f"{confidence:.2%}",
            'timestamp': timestamp,
            'message': f'{action_text} successful for {user_profile["name"]}!'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/attendance', methods=['GET'])
def get_attendance():
    """Get attendance records"""
    try:
        user_id = request.args.get('user_id', '')
        month = request.args.get('month', '')
        
        if user_id:
            # Get specific user's attendance
            user_profile = attendance_manager.get_user_profile(user_id)
            if not user_profile:
                return jsonify({'success': False, 'error': 'User not found'}), 404
            
            # Read attendance records
            records = attendance_manager.get_user_attendance(user_id, month)
            
            return jsonify({
                'success': True,
                'user': user_profile,
                'records': records
            })
        else:
            # Get all users
            users_dir = Path("data/users")
            users = []
            
            for user_file in users_dir.glob("*.json"):
                with open(user_file, 'r') as f:
                    user_data = json.load(f)
                    users.append({
                        'user_id': user_data.get('user_id', ''),
                        'name': user_data.get('name', ''),
                        'department': user_data.get('department', ''),
                        'total_days': user_data.get('total_days', 0)
                    })
            
            return jsonify({
                'success': True,
                'users': users
            })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/users/<user_id>', methods=['GET'])
def get_user(user_id):
    """Get user profile"""
    try:
        user_profile = attendance_manager.get_user_profile(user_id)
        if not user_profile:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        return jsonify({
            'success': True,
            'user': user_profile
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    try:
        users_dir = Path("data/users")
        total_users = len(list(users_dir.glob("*.json")))
        
        # Get today's attendance count
        today = datetime.now().strftime("%Y-%m-%d")
        attendance_file = Path("data/attendance") / f"attendance_{datetime.now().strftime('%Y-%m')}.csv"
        
        today_count = 0
        if attendance_file.exists():
            import pandas as pd
            df = pd.read_csv(attendance_file)
            today_count = len(df[df['date'] == today])
        
        return jsonify({
            'success': True,
            'total_users': total_users,
            'today_attendance': today_count,
            'timestamp': get_timestamp()
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    # Ensure data directories exist
    Path("data/users").mkdir(parents=True, exist_ok=True)
    Path("data/embeddings").mkdir(parents=True, exist_ok=True)
    Path("data/attendance").mkdir(parents=True, exist_ok=True)
    
    # Run the app (using port 5001 to avoid macOS AirPlay conflict)
    import os
    port = int(os.environ.get('PORT', 5001))
    app.run(debug=True, host='0.0.0.0', port=port)
