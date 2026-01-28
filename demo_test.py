"""
Demo Script - Test Face Detection and Recognition Without Full System

This script allows you to quickly test:
1. Camera access
2. Face detection
3. Landmark detection (for liveness)

Run this to verify your setup before running the full application.
"""

import cv2
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

try:
    from src.face_detector import FaceDetector
    from src.utils import draw_face_box, put_text_with_background
    import face_recognition
    print("✓ All imports successful!")
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("\nPlease install dependencies:")
    print("  pip install -r requirements.txt")
    sys.exit(1)


def test_camera():
    """Test if camera is accessible."""
    print("\n" + "="*60)
    print("TESTING CAMERA ACCESS")
    print("="*60)
    
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Cannot access camera!")
        print("\nTroubleshooting:")
        print("  1. Check if camera is connected")
        print("  2. Close other apps using camera")
        print("  3. Check camera permissions")
        print("  4. Try different camera index: cv2.VideoCapture(1)")
        return False
    
    ret, frame = cap.read()
    if not ret:
        print("❌ Cannot read from camera!")
        cap.release()
        return False
    
    print(f"✓ Camera accessible!")
    print(f"  Resolution: {frame.shape[1]}x{frame.shape[0]}")
    print(f"  Channels: {frame.shape[2]}")
    
    cap.release()
    return True


def test_face_detection():
    """Test face detection with live camera feed."""
    print("\n" + "="*60)
    print("TESTING FACE DETECTION")
    print("="*60)
    print("\nInstructions:")
    print("  - Position your face in front of camera")
    print("  - Press 'q' to quit")
    print("  - Press 's' to take screenshot\n")
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Cannot access camera!")
        return
    
    detector = FaceDetector(model="hog")
    frame_count = 0
    detection_count = 0
    
    print("Starting detection...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Mirror frame
        frame = cv2.flip(frame, 1)
        display_frame = frame.copy()
        
        # Detect faces
        face_locations = detector.detect_faces(frame)
        
        frame_count += 1
        if len(face_locations) > 0:
            detection_count += 1
        
        # Draw results
        if len(face_locations) == 0:
            put_text_with_background(
                display_frame,
                "No face detected",
                (10, 30),
                text_color=(0, 0, 255)
            )
        else:
            for i, face_location in enumerate(face_locations):
                draw_face_box(
                    display_frame,
                    face_location,
                    f"Face {i+1}",
                    (0, 255, 0)
                )
        
        # Show stats
        detection_rate = (detection_count / frame_count * 100) if frame_count > 0 else 0
        put_text_with_background(
            display_frame,
            f"Detections: {detection_count}/{frame_count} ({detection_rate:.1f}%)",
            (10, display_frame.shape[0] - 20),
            text_color=(255, 255, 255)
        )
        
        cv2.imshow('Face Detection Test', display_frame)
        
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            break
        elif key == ord('s'):
            filename = f"screenshot_{frame_count}.jpg"
            cv2.imwrite(filename, display_frame)
            print(f"Screenshot saved: {filename}")
    
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"\n✓ Detection test complete!")
    print(f"  Total frames: {frame_count}")
    print(f"  Faces detected: {detection_count}")
    print(f"  Detection rate: {detection_rate:.1f}%")


def test_landmarks():
    """Test facial landmark detection."""
    print("\n" + "="*60)
    print("TESTING FACIAL LANDMARKS")
    print("="*60)
    print("\nInstructions:")
    print("  - Position your face in front of camera")
    print("  - Landmarks will be drawn on your face")
    print("  - Press 'q' to quit\n")
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Cannot access camera!")
        return
    
    detector = FaceDetector(model="hog")
    
    print("Starting landmark detection...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Mirror frame
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        display_frame = frame.copy()
        
        # Detect faces
        face_locations = detector.detect_faces(frame)
        
        if len(face_locations) > 0:
            # Get landmarks for first face
            face_landmarks_list = face_recognition.face_landmarks(rgb_frame, face_locations)
            
            if face_landmarks_list:
                face_landmarks = face_landmarks_list[0]
                
                # Draw all landmarks
                for feature_name, points in face_landmarks.items():
                    # Draw feature outline
                    import numpy as np
                    points_array = np.array(points)
                    cv2.polylines(display_frame, [points_array], False, (0, 255, 0), 1)
                    
                    # Draw individual points
                    for point in points:
                        cv2.circle(display_frame, point, 1, (0, 0, 255), -1)
                
                put_text_with_background(
                    display_frame,
                    "Landmarks detected",
                    (10, 30),
                    text_color=(0, 255, 0)
                )
        else:
            put_text_with_background(
                display_frame,
                "No face detected",
                (10, 30),
                text_color=(0, 0, 255)
            )
        
        cv2.imshow('Facial Landmarks Test', display_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    print("\n✓ Landmark test complete!")


def run_all_tests():
    """Run all tests."""
    print("\n")
    print("="*60)
    print("FACE DETECTION & RECOGNITION DEMO")
    print("="*60)
    
    # Test 1: Camera
    if not test_camera():
        print("\n❌ Camera test failed. Cannot proceed.")
        return
    
    # Test 2: Face Detection
    input("\nPress Enter to test face detection...")
    test_face_detection()
    
    # Test 3: Landmarks
    input("\nPress Enter to test landmark detection...")
    test_landmarks()
    
    print("\n" + "="*60)
    print("ALL TESTS COMPLETE!")
    print("="*60)
    print("\nIf all tests passed, you're ready to run the main application:")
    print("  python main.py")
    print("\n")


if __name__ == "__main__":
    try:
        run_all_tests()
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user.")
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
