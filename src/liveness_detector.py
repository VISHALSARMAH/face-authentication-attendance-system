"""
Liveness Detection Module

This module implements basic anti-spoofing measures to prevent photo/video attacks.

Implemented Methods:
1. Eye Blink Detection - Detects eye closure using Eye Aspect Ratio (EAR)
2. Head Movement Detection - Tracks face position changes across frames
3. Multiple Frame Consistency - Ensures face is detected consistently

Technical Details:
- Eye Aspect Ratio (EAR): Proposed by Soukupová and Čech (2016)
  EAR = (||p2-p6|| + ||p3-p5||) / (2 * ||p1-p4||)
  where p1-p6 are eye landmark points
  
- EAR < 0.25 typically indicates closed eye
- A blink is: EAR drops below threshold, then rises back up
- Head movement: Track centroid displacement > threshold

Limitations:
- Can be fooled by video replays with blinking
- Deep learning methods (texture analysis, depth estimation) are more robust
- Professional spoof attacks may bypass these basic checks
"""

import cv2
import numpy as np
import dlib
from scipy.spatial import distance
from collections import deque


class LivenessDetector:
    """
    Basic liveness detection using blink detection and head movement.
    
    This provides a first line of defense against photo spoofing attacks.
    For production systems, consider adding:
    - 3D depth analysis
    - Texture analysis (print vs. real skin)
    - Challenge-response (e.g., "look left", "smile")
    """
    
    # Eye Aspect Ratio threshold for blink detection
    EAR_THRESHOLD = 0.25
    
    # Number of consecutive frames eye must be below threshold
    EAR_CONSEC_FRAMES = 2
    
    # Head movement threshold (pixels)
    MOVEMENT_THRESHOLD = 30
    
    def __init__(self, predictor_path=None):
        """
        Initialize liveness detector.
        
        Args:
            predictor_path: Path to dlib's facial landmark predictor
                          If None, uses face_recognition's built-in landmarks
        """
        self.predictor_path = predictor_path
        self.blink_counter = 0
        self.frame_counter = 0
        self.total_blinks = 0
        
        # Track face positions for movement detection
        self.face_positions = deque(maxlen=10)
        
        # Track detection consistency
        self.detection_history = deque(maxlen=30)  # 1 second at 30 fps
        
    def calculate_ear(self, eye_points):
        """
        Calculate Eye Aspect Ratio.
        
        Args:
            eye_points: Array of 6 (x, y) coordinates for eye landmarks
            
        Returns:
            float: Eye aspect ratio
        """
        # Compute euclidean distances between vertical landmarks
        A = distance.euclidean(eye_points[1], eye_points[5])
        B = distance.euclidean(eye_points[2], eye_points[4])
        
        # Compute euclidean distance between horizontal landmarks
        C = distance.euclidean(eye_points[0], eye_points[3])
        
        # Eye aspect ratio
        ear = (A + B) / (2.0 * C)
        
        return ear
    
    def detect_blink(self, frame, face_location):
        """
        Detect eye blinks using Eye Aspect Ratio.
        
        Args:
            frame: BGR image
            face_location: (top, right, bottom, left) tuple
            
        Returns:
            tuple: (blink_detected, ear_value, frame_with_landmarks)
        """
        import face_recognition
        
        # Convert to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Get facial landmarks
        face_landmarks_list = face_recognition.face_landmarks(rgb_frame, [face_location])
        
        if not face_landmarks_list:
            return False, 0, frame
        
        face_landmarks = face_landmarks_list[0]
        
        # Extract eye coordinates
        left_eye = np.array(face_landmarks['left_eye'])
        right_eye = np.array(face_landmarks['right_eye'])
        
        # Calculate EAR for both eyes
        left_ear = self.calculate_ear(left_eye)
        right_ear = self.calculate_ear(right_eye)
        
        # Average EAR
        ear = (left_ear + right_ear) / 2.0
        
        # Draw eye contours
        annotated_frame = frame.copy()
        cv2.polylines(annotated_frame, [left_eye], True, (0, 255, 0), 1)
        cv2.polylines(annotated_frame, [right_eye], True, (0, 255, 0), 1)
        
        # Check if eye is closed
        blink_detected = False
        
        if ear < self.EAR_THRESHOLD:
            self.frame_counter += 1
        else:
            # Eye is open again
            if self.frame_counter >= self.EAR_CONSEC_FRAMES:
                self.total_blinks += 1
                blink_detected = True
            self.frame_counter = 0
        
        # Add EAR value to frame
        cv2.putText(annotated_frame, f"EAR: {ear:.2f}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(annotated_frame, f"Blinks: {self.total_blinks}", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        return blink_detected, ear, annotated_frame
    
    def detect_movement(self, face_location):
        """
        Detect head movement by tracking face centroid.
        
        Args:
            face_location: (top, right, bottom, left) tuple
            
        Returns:
            tuple: (movement_detected, displacement)
        """
        top, right, bottom, left = face_location
        
        # Calculate face centroid
        centroid_x = (left + right) // 2
        centroid_y = (top + bottom) // 2
        current_position = (centroid_x, centroid_y)
        
        # Add to history
        self.face_positions.append(current_position)
        
        # Need at least 2 positions to detect movement
        if len(self.face_positions) < 2:
            return False, 0
        
        # Calculate displacement from first position
        first_position = self.face_positions[0]
        displacement = np.sqrt(
            (current_position[0] - first_position[0])**2 +
            (current_position[1] - first_position[1])**2
        )
        
        movement_detected = displacement > self.MOVEMENT_THRESHOLD
        
        return movement_detected, displacement
    
    def check_detection_consistency(self, face_detected):
        """
        Track detection consistency to identify video replays.
        
        A real face should have natural micro-movements causing slight
        detection variations. Perfect consistency may indicate a static photo.
        
        Args:
            face_detected: Boolean indicating if face was detected
            
        Returns:
            float: Consistency score (0-1, higher = more consistent)
        """
        self.detection_history.append(1 if face_detected else 0)
        
        if len(self.detection_history) < 10:
            return 0.5  # Not enough data
        
        # Calculate detection rate
        detection_rate = sum(self.detection_history) / len(self.detection_history)
        
        return detection_rate
    
    def perform_liveness_check(self, frame, face_location, require_blink=True, 
                               require_movement=False, check_duration=3):
        """
        Perform comprehensive liveness check.
        
        Args:
            frame: BGR image
            face_location: (top, right, bottom, left) tuple
            require_blink: Whether to require blink detection
            require_movement: Whether to require head movement
            check_duration: Seconds to perform check
            
        Returns:
            dict: Liveness check results
        """
        blink_detected, ear, annotated_frame = self.detect_blink(frame, face_location)
        movement_detected, displacement = self.detect_movement(face_location)
        consistency = self.check_detection_consistency(face_location is not None)
        
        # Determine if liveness check passed
        passed = True
        
        if require_blink and self.total_blinks == 0:
            passed = False
            
        if require_movement and not movement_detected:
            passed = False
        
        # Very high consistency (>0.95) might indicate static photo
        if consistency > 0.98:
            passed = False
        
        return {
            'passed': passed,
            'blink_detected': blink_detected,
            'total_blinks': self.total_blinks,
            'ear': ear,
            'movement_detected': movement_detected,
            'displacement': displacement,
            'consistency': consistency,
            'annotated_frame': annotated_frame
        }
    
    def reset(self):
        """
        Reset liveness detector state.
        """
        self.blink_counter = 0
        self.frame_counter = 0
        self.total_blinks = 0
        self.face_positions.clear()
        self.detection_history.clear()
    
    def get_liveness_instructions(self):
        """
        Get instructions for user to prove liveness.
        
        Returns:
            list: List of instruction strings
        """
        return [
            "Please look at the camera",
            "Blink naturally 2-3 times",
            "Move your head slightly",
            "Keep face in frame"
        ]
    
    @staticmethod
    def draw_liveness_status(frame, liveness_result):
        """
        Draw liveness check status on frame.
        
        Args:
            frame: BGR image
            liveness_result: Dict from perform_liveness_check()
            
        Returns:
            Annotated frame
        """
        annotated = frame.copy()
        
        # Status color
        color = (0, 255, 0) if liveness_result['passed'] else (0, 0, 255)
        status = "LIVE" if liveness_result['passed'] else "CHECKING..."
        
        # Draw status
        cv2.putText(annotated, f"Status: {status}", (10, 90),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        # Draw blink count
        cv2.putText(annotated, f"Blinks: {liveness_result['total_blinks']}", (10, 120),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Draw movement status
        movement_text = "Movement: YES" if liveness_result['movement_detected'] else "Movement: NO"
        cv2.putText(annotated, movement_text, (10, 150),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return annotated
