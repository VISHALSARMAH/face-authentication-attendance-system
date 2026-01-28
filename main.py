"""
Face Authentication Attendance System - Main Application

This is the main entry point for the Face Authentication Attendance System.
Provides a menu-driven interface for:
- Registering new users
- Marking attendance (punch-in/punch-out)
- Viewing attendance records
- Managing user profiles
"""

import cv2
import sys
import time
from pathlib import Path

# Add src directory to path
sys.path.append(str(Path(__file__).parent / 'src'))

from src.face_detector import FaceDetector
from src.face_recognizer import FaceRecognizer
from src.liveness_detector import LivenessDetector
from src.attendance_manager import AttendanceManager
from src.utils import (
    draw_face_box, put_text_with_background, draw_instruction_box,
    calculate_face_quality_score, print_header, print_separator,
    clear_screen, get_timestamp
)


class FaceAttendanceSystem:
    """
    Main Face Authentication Attendance System.
    
    Integrates face detection, recognition, liveness detection, and attendance management.
    """
    
    def __init__(self):
        """Initialize the system components."""
        print("Initializing Face Authentication Attendance System...")
        
        self.face_detector = FaceDetector(model="hog")
        self.face_recognizer = FaceRecognizer(
            embeddings_dir="data/embeddings",
            threshold=0.6
        )
        self.liveness_detector = LivenessDetector()
        self.attendance_manager = AttendanceManager(
            users_dir="data/users",
            attendance_dir="data/attendance"
        )
        
        print("✓ System initialized successfully!\n")
    
    def register_new_user(self):
        """
        Register a new user with face capture and liveness check.
        """
        print_header("USER REGISTRATION")
        
        # Get user details
        name = input("Enter full name: ").strip()
        if not name:
            print("❌ Name cannot be empty!")
            return
        
        user_id = input("Enter user ID (or press Enter to auto-generate): ").strip()
        if not user_id:
            from src.utils import generate_user_id
            user_id = generate_user_id(name)
            print(f"Generated user ID: {user_id}")
        
        email = input("Enter email (optional): ").strip()
        department = input("Enter department (optional): ").strip()
        
        # Check if user already exists
        if self.attendance_manager.get_user_profile(user_id):
            print(f"❌ User ID '{user_id}' already exists!")
            return
        
        # Start face capture
        print("\n📸 Starting face capture...")
        print("Instructions:")
        print("  1. Position your face in the center")
        print("  2. Look directly at the camera")
        print("  3. Ensure good lighting")
        print("  4. Blink naturally 2-3 times")
        print("\nPress 's' to capture or 'q' to cancel\n")
        
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("❌ Cannot access camera!")
            return
        
        self.liveness_detector.reset()
        face_captured = False
        quality_threshold = 50
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Mirror the frame
            frame = cv2.flip(frame, 1)
            display_frame = frame.copy()
            
            # Detect faces
            face_locations = self.face_detector.detect_faces(frame)
            
            if len(face_locations) == 0:
                put_text_with_background(
                    display_frame,
                    "No face detected",
                    (10, 30),
                    text_color=(0, 0, 255)
                )
            elif len(face_locations) > 1:
                put_text_with_background(
                    display_frame,
                    "Multiple faces detected - please ensure only one person",
                    (10, 30),
                    text_color=(0, 0, 255)
                )
            else:
                face_location = face_locations[0]
                
                # Calculate quality score
                quality_score = calculate_face_quality_score(frame, face_location)
                
                # Perform liveness check
                liveness_result = self.liveness_detector.perform_liveness_check(
                    frame, face_location
                )
                
                # Draw face box
                color = (0, 255, 0) if quality_score >= quality_threshold else (0, 165, 255)
                draw_face_box(display_frame, face_location, f"Quality: {quality_score:.0f}%", color)
                
                # Draw liveness status
                put_text_with_background(
                    display_frame,
                    f"Blinks: {liveness_result['total_blinks']}",
                    (10, 30),
                    text_color=(0, 255, 0) if liveness_result['total_blinks'] >= 2 else (255, 255, 255)
                )
                
                # Show instructions
                status = "Ready to capture! Press 's'" if (quality_score >= quality_threshold and liveness_result['total_blinks'] >= 2) else "Keep blinking naturally..."
                put_text_with_background(
                    display_frame,
                    status,
                    (10, 60),
                    text_color=(0, 255, 0) if quality_score >= quality_threshold else (255, 255, 255)
                )
            
            cv2.imshow('Register Face', display_frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('s'):
                if len(face_locations) == 1:
                    face_location = face_locations[0]
                    quality_score = calculate_face_quality_score(frame, face_location)
                    
                    if quality_score >= quality_threshold:
                        # Check liveness
                        if self.liveness_detector.total_blinks >= 2:
                            # Register the face
                            success = self.face_recognizer.register_face(
                                user_id, frame, face_location
                            )
                            
                            if success:
                                # Register user profile
                                self.attendance_manager.register_user(
                                    user_id, name, email, department
                                )
                                print(f"\n✓ User {name} registered successfully!")
                                face_captured = True
                                break
                            else:
                                print("\n❌ Failed to register face. Please try again.")
                        else:
                            print("\n❌ Liveness check failed. Please blink 2-3 times naturally.")
                    else:
                        print(f"\n❌ Face quality too low ({quality_score:.0f}%). Please improve lighting or move closer.")
                else:
                    print("\n❌ Please ensure exactly one face is visible.")
            
            elif key == ord('q'):
                print("\n❌ Registration cancelled.")
                break
        
        cap.release()
        cv2.destroyAllWindows()
    
    def authenticate_and_punch(self, action='punch-in'):
        """
        Authenticate user and mark attendance.
        
        Args:
            action: 'punch-in' or 'punch-out'
        """
        action_title = "PUNCH IN" if action == 'punch-in' else "PUNCH OUT"
        print_header(action_title)
        
        print("📸 Starting authentication...")
        print("Instructions:")
        print("  1. Look at the camera")
        print("  2. Blink naturally")
        print("  3. Keep your face in frame")
        print("\nPress 'q' to cancel\n")
        
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("❌ Cannot access camera!")
            return
        
        self.liveness_detector.reset()
        authenticated = False
        recognition_start_time = time.time()
        timeout = 30  # seconds
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Mirror the frame
            frame = cv2.flip(frame, 1)
            display_frame = frame.copy()
            
            # Check timeout
            elapsed = time.time() - recognition_start_time
            if elapsed > timeout:
                print(f"\n❌ Authentication timeout ({timeout}s)")
                break
            
            # Detect faces
            face_locations = self.face_detector.detect_faces(frame)
            
            if len(face_locations) == 0:
                put_text_with_background(
                    display_frame,
                    "No face detected",
                    (10, 30),
                    text_color=(0, 0, 255)
                )
            elif len(face_locations) > 1:
                put_text_with_background(
                    display_frame,
                    "Multiple faces - please ensure only one person",
                    (10, 30),
                    text_color=(0, 0, 255)
                )
            else:
                face_location = face_locations[0]
                
                # Perform liveness check
                liveness_result = self.liveness_detector.perform_liveness_check(
                    frame, face_location
                )
                
                # Recognize face
                user_id, confidence = self.face_recognizer.recognize_face(frame, face_location)
                
                if user_id and liveness_result['total_blinks'] >= 1:
                    # Get user profile
                    user_profile = self.attendance_manager.get_user_profile(user_id)
                    
                    if user_profile:
                        similarity = self.face_recognizer.calculate_similarity_score(confidence)
                        
                        # Draw success
                        draw_face_box(
                            display_frame, face_location,
                            f"{user_profile['name']} ({similarity:.0f}%)",
                            (0, 255, 0)
                        )
                        
                        put_text_with_background(
                            display_frame,
                            f"✓ Authenticated: {user_profile['name']}",
                            (10, 30),
                            text_color=(0, 255, 0)
                        )
                        
                        # Mark attendance
                        if action == 'punch-in':
                            success, message = self.attendance_manager.punch_in(user_id)
                        else:
                            success, message = self.attendance_manager.punch_out(user_id)
                        
                        print(f"\n{'✓' if success else '❌'} {message}")
                        
                        cv2.imshow('Authentication', display_frame)
                        cv2.waitKey(2000)  # Show success for 2 seconds
                        
                        authenticated = True
                        break
                else:
                    # Draw unknown face
                    draw_face_box(display_frame, face_location, "Unknown", (0, 0, 255))
                    put_text_with_background(
                        display_frame,
                        f"Blinks: {liveness_result['total_blinks']} - Keep blinking",
                        (10, 30),
                        text_color=(255, 255, 0)
                    )
            
            # Show timeout
            remaining = int(timeout - elapsed)
            put_text_with_background(
                display_frame,
                f"Time: {remaining}s",
                (10, 60),
                text_color=(255, 255, 255)
            )
            
            cv2.imshow('Authentication', display_frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\n❌ Authentication cancelled.")
                break
        
        cap.release()
        cv2.destroyAllWindows()
    
    def view_attendance_log(self):
        """View attendance records."""
        print_header("ATTENDANCE LOG")
        
        print("1. View my attendance")
        print("2. View all attendance (today)")
        print("3. View user summary")
        choice = input("\nSelect option: ").strip()
        
        if choice == '1':
            user_id = input("Enter your user ID: ").strip()
            records = self.attendance_manager.get_user_attendance(user_id)
            
            if records.empty:
                print(f"\n❌ No attendance records found for user '{user_id}'")
            else:
                print(f"\n📋 Attendance for {user_id}:")
                print(records.to_string(index=False))
                
        elif choice == '2':
            records = self.attendance_manager.get_daily_attendance()
            
            if records.empty:
                print("\n❌ No attendance records for today")
            else:
                print(f"\n📋 Today's Attendance ({get_timestamp().split()[0]}):")
                print(records.to_string(index=False))
                
        elif choice == '3':
            user_id = input("Enter user ID (or leave empty for all users): ").strip()
            user_id = user_id if user_id else None
            
            summary = self.attendance_manager.generate_summary_report(user_id)
            
            if summary:
                print(f"\n📊 Attendance Summary:")
                print_separator()
                for key, value in summary.items():
                    print(f"{key.replace('_', ' ').title()}: {value}")
                print_separator()
            else:
                print("\n❌ No data available")
    
    def list_users(self):
        """List all registered users."""
        print_header("REGISTERED USERS")
        
        users = self.attendance_manager.get_all_users()
        
        if not users:
            print("❌ No users registered yet.")
        else:
            print(f"Total users: {len(users)}\n")
            print_separator()
            for user in users:
                print(f"ID: {user['user_id']}")
                print(f"Name: {user['name']}")
                print(f"Email: {user.get('email', 'N/A')}")
                print(f"Department: {user.get('department', 'N/A')}")
                print(f"Registered: {user.get('registered_date', 'N/A')}")
                print_separator()
    
    def run(self):
        """Run the main application loop."""
        while True:
            clear_screen()
            print_header("FACE AUTHENTICATION ATTENDANCE SYSTEM")
            
            print("1. Register New User")
            print("2. Punch In")
            print("3. Punch Out")
            print("4. View Attendance Log")
            print("5. List All Users")
            print("6. Exit")
            
            print_separator()
            choice = input("Select an option (1-6): ").strip()
            
            if choice == '1':
                self.register_new_user()
            elif choice == '2':
                self.authenticate_and_punch('punch-in')
            elif choice == '3':
                self.authenticate_and_punch('punch-out')
            elif choice == '4':
                self.view_attendance_log()
            elif choice == '5':
                self.list_users()
            elif choice == '6':
                print("\n👋 Thank you for using Face Attendance System!")
                break
            else:
                print("\n❌ Invalid option. Please try again.")
            
            input("\nPress Enter to continue...")


def main():
    """Main entry point."""
    try:
        system = FaceAttendanceSystem()
        system.run()
    except KeyboardInterrupt:
        print("\n\n👋 System interrupted. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
