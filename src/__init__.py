"""
Face Authentication Attendance System

A complete face recognition-based attendance system with anti-spoofing capabilities.
"""

__version__ = "1.0.0"
__author__ = "Face Attendance System"

from .face_detector import FaceDetector
from .face_recognizer import FaceRecognizer
from .liveness_detector import LivenessDetector
from .attendance_manager import AttendanceManager

__all__ = [
    'FaceDetector',
    'FaceRecognizer',
    'LivenessDetector',
    'AttendanceManager'
]
