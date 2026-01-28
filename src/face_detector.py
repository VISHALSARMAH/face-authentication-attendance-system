"""
Face Detection Module

This module handles face detection using two methods:
1. HOG (Histogram of Oriented Gradients) - Fast, CPU-friendly
2. CNN (Convolutional Neural Network) - More accurate, requires more compute

The HOG method is used by default for real-time performance.
"""

import cv2
import face_recognition
import numpy as np


class FaceDetector:
    """
    Face detector using dlib's HOG-based detector for real-time performance.
    
    Technical Details:
    - Uses HOG (Histogram of Oriented Gradients) for feature extraction
    - Dlib's implementation is optimized for frontal faces
    - Detection threshold can be adjusted for sensitivity
    - Works well in varying lighting with preprocessing
    """
    
    def __init__(self, model="hog", upsample=1):
        """
        Initialize the face detector.
        
        Args:
            model (str): Detection model - 'hog' (fast, CPU) or 'cnn' (accurate, GPU recommended)
            upsample (int): Number of times to upsample image before detection (higher = slower but more accurate)
        """
        self.model = model
        self.upsample = upsample
        
    def detect_faces(self, frame):
        """
        Detect faces in a frame.
        
        Args:
            frame: BGR image (OpenCV format)
            
        Returns:
            list: List of face locations as (top, right, bottom, left) tuples
        """
        # Convert BGR to RGB (face_recognition uses RGB)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Detect faces
        face_locations = face_recognition.face_locations(
            rgb_frame,
            number_of_times_to_upsample=self.upsample,
            model=self.model
        )
        
        return face_locations
    
    def detect_and_draw(self, frame, color=(0, 255, 0), thickness=2):
        """
        Detect faces and draw bounding boxes.
        
        Args:
            frame: BGR image
            color: BGR color tuple for bounding box
            thickness: Line thickness
            
        Returns:
            tuple: (annotated_frame, face_locations)
        """
        face_locations = self.detect_faces(frame)
        annotated_frame = frame.copy()
        
        for (top, right, bottom, left) in face_locations:
            # Draw rectangle around face
            cv2.rectangle(annotated_frame, (left, top), (right, bottom), color, thickness)
            
        return annotated_frame, face_locations
    
    def get_face_roi(self, frame, face_location, padding=0):
        """
        Extract face region of interest (ROI) from frame.
        
        Args:
            frame: BGR image
            face_location: (top, right, bottom, left) tuple
            padding: Pixels to add around face for context
            
        Returns:
            Face ROI as numpy array, or None if invalid
        """
        top, right, bottom, left = face_location
        
        # Add padding
        height, width = frame.shape[:2]
        top = max(0, top - padding)
        bottom = min(height, bottom + padding)
        left = max(0, left - padding)
        right = min(width, right + padding)
        
        # Extract ROI
        face_roi = frame[top:bottom, left:right]
        
        if face_roi.size == 0:
            return None
            
        return face_roi
    
    def preprocess_frame(self, frame, target_size=None):
        """
        Preprocess frame for better detection in varying conditions.
        
        Args:
            frame: Input BGR image
            target_size: Optional (width, height) to resize to
            
        Returns:
            Preprocessed frame
        """
        processed = frame.copy()
        
        # Resize if specified
        if target_size:
            processed = cv2.resize(processed, target_size)
        
        # Apply histogram equalization for better lighting normalization
        # Convert to YUV color space
        yuv = cv2.cvtColor(processed, cv2.COLOR_BGR2YUV)
        
        # Equalize the histogram of the Y channel
        yuv[:, :, 0] = cv2.equalizeHist(yuv[:, :, 0])
        
        # Convert back to BGR
        processed = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR)
        
        return processed
    
    @staticmethod
    def is_valid_detection(face_location, frame_shape, min_size=50):
        """
        Validate if detected face meets quality criteria.
        
        Args:
            face_location: (top, right, bottom, left) tuple
            frame_shape: (height, width) of frame
            min_size: Minimum face dimension in pixels
            
        Returns:
            bool: True if detection is valid
        """
        top, right, bottom, left = face_location
        height = bottom - top
        width = right - left
        
        # Check minimum size
        if height < min_size or width < min_size:
            return False
        
        # Check aspect ratio (faces should be roughly square)
        aspect_ratio = width / height
        if aspect_ratio < 0.5 or aspect_ratio > 2.0:
            return False
        
        return True
