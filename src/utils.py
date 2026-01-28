"""
Utility Functions

Helper functions for the Face Authentication Attendance System.
"""

import cv2
import numpy as np
from datetime import datetime
import os


def draw_face_box(frame, face_location, label=None, color=(0, 255, 0), thickness=2):
    """
    Draw a bounding box around a face with optional label.
    
    Args:
        frame: BGR image
        face_location: (top, right, bottom, left) tuple
        label: Optional text label
        color: BGR color tuple
        thickness: Line thickness
        
    Returns:
        Annotated frame
    """
    top, right, bottom, left = face_location
    
    # Draw rectangle
    cv2.rectangle(frame, (left, top), (right, bottom), color, thickness)
    
    # Draw label if provided
    if label:
        # Calculate text size
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        font_thickness = 2
        
        (text_width, text_height), baseline = cv2.getTextSize(
            label, font, font_scale, font_thickness
        )
        
        # Draw label background
        cv2.rectangle(
            frame,
            (left, top - text_height - 10),
            (left + text_width, top),
            color,
            -1
        )
        
        # Draw label text
        cv2.putText(
            frame,
            label,
            (left, top - 5),
            font,
            font_scale,
            (255, 255, 255),
            font_thickness
        )
    
    return frame


def resize_frame(frame, width=None, height=None, inter=cv2.INTER_AREA):
    """
    Resize frame while maintaining aspect ratio.
    
    Args:
        frame: Input image
        width: Target width (optional)
        height: Target height (optional)
        inter: Interpolation method
        
    Returns:
        Resized frame
    """
    dim = None
    (h, w) = frame.shape[:2]
    
    if width is None and height is None:
        return frame
    
    if width is None:
        r = height / float(h)
        dim = (int(w * r), height)
    else:
        r = width / float(w)
        dim = (width, int(h * r))
    
    resized = cv2.resize(frame, dim, interpolation=inter)
    return resized


def enhance_image_quality(frame):
    """
    Enhance image quality for better face detection/recognition.
    
    Args:
        frame: Input BGR image
        
    Returns:
        Enhanced frame
    """
    # Convert to LAB color space
    lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
    
    # Split channels
    l, a, b = cv2.split(lab)
    
    # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) to L channel
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    l = clahe.apply(l)
    
    # Merge channels
    enhanced_lab = cv2.merge([l, a, b])
    
    # Convert back to BGR
    enhanced = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)
    
    # Optional: Slight denoising
    enhanced = cv2.fastNlMeansDenoisingColored(enhanced, None, 10, 10, 7, 21)
    
    return enhanced


def put_text_with_background(frame, text, position, font_scale=0.7, 
                             text_color=(255, 255, 255), bg_color=(0, 0, 0),
                             font=cv2.FONT_HERSHEY_SIMPLEX, thickness=2):
    """
    Put text with background rectangle for better visibility.
    
    Args:
        frame: BGR image
        text: Text string
        position: (x, y) tuple for bottom-left of text
        font_scale: Font scale factor
        text_color: BGR color for text
        bg_color: BGR color for background
        font: Font type
        thickness: Text thickness
        
    Returns:
        Annotated frame
    """
    x, y = position
    
    # Get text size
    (text_width, text_height), baseline = cv2.getTextSize(
        text, font, font_scale, thickness
    )
    
    # Draw background rectangle
    cv2.rectangle(
        frame,
        (x, y - text_height - 5),
        (x + text_width, y + baseline),
        bg_color,
        -1
    )
    
    # Draw text
    cv2.putText(
        frame,
        text,
        (x, y),
        font,
        font_scale,
        text_color,
        thickness
    )
    
    return frame


def create_grid_overlay(frame, grid_size=3, color=(255, 255, 255), thickness=1):
    """
    Create a grid overlay for better face positioning guidance.
    
    Args:
        frame: BGR image
        grid_size: Number of grid lines (3 = rule of thirds)
        color: BGR color
        thickness: Line thickness
        
    Returns:
        Frame with grid overlay
    """
    h, w = frame.shape[:2]
    overlay = frame.copy()
    
    # Vertical lines
    for i in range(1, grid_size):
        x = int(w * i / grid_size)
        cv2.line(overlay, (x, 0), (x, h), color, thickness)
    
    # Horizontal lines
    for i in range(1, grid_size):
        y = int(h * i / grid_size)
        cv2.line(overlay, (0, y), (w, y), color, thickness)
    
    # Blend with original
    result = cv2.addWeighted(frame, 0.8, overlay, 0.2, 0)
    
    return result


def draw_countdown(frame, seconds_remaining, position=None):
    """
    Draw a countdown timer on the frame.
    
    Args:
        frame: BGR image
        seconds_remaining: Seconds remaining
        position: Optional (x, y) position, defaults to center
        
    Returns:
        Annotated frame
    """
    h, w = frame.shape[:2]
    
    if position is None:
        position = (w // 2 - 50, h // 2)
    
    # Draw countdown
    text = str(int(seconds_remaining))
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 3
    thickness = 5
    
    # Get text size for centering
    (text_width, text_height), _ = cv2.getTextSize(text, font, font_scale, thickness)
    
    x = position[0] - text_width // 2
    y = position[1] + text_height // 2
    
    # Draw with shadow effect
    cv2.putText(frame, text, (x + 3, y + 3), font, font_scale, (0, 0, 0), thickness + 2)
    cv2.putText(frame, text, (x, y), font, font_scale, (0, 255, 0), thickness)
    
    return frame


def draw_instruction_box(frame, instructions, position=(10, 30)):
    """
    Draw instruction text box on frame.
    
    Args:
        frame: BGR image
        instructions: List of instruction strings
        position: (x, y) starting position
        
    Returns:
        Annotated frame
    """
    x, y = position
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.6
    thickness = 2
    line_height = 30
    
    for i, instruction in enumerate(instructions):
        current_y = y + (i * line_height)
        put_text_with_background(
            frame,
            instruction,
            (x, current_y),
            font_scale=font_scale,
            text_color=(255, 255, 255),
            bg_color=(0, 0, 0),
            thickness=thickness
        )
    
    return frame


def calculate_face_quality_score(frame, face_location):
    """
    Calculate a quality score for a detected face.
    
    Considers:
    - Face size (larger is better)
    - Face brightness (not too dark/bright)
    - Face sharpness (Laplacian variance)
    
    Args:
        frame: BGR image
        face_location: (top, right, bottom, left) tuple
        
    Returns:
        float: Quality score (0-100)
    """
    top, right, bottom, left = face_location
    
    # Extract face ROI
    face_roi = frame[top:bottom, left:right]
    
    if face_roi.size == 0:
        return 0
    
    # 1. Size score (normalized to frame size)
    face_area = (bottom - top) * (right - left)
    frame_area = frame.shape[0] * frame.shape[1]
    size_ratio = face_area / frame_area
    size_score = min(100, size_ratio * 500)  # Scale to 0-100
    
    # 2. Brightness score
    gray_face = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
    mean_brightness = np.mean(gray_face)
    # Ideal brightness around 128, score decreases as it deviates
    brightness_score = 100 - abs(128 - mean_brightness) / 128 * 100
    
    # 3. Sharpness score (Laplacian variance)
    laplacian = cv2.Laplacian(gray_face, cv2.CV_64F)
    sharpness = laplacian.var()
    sharpness_score = min(100, sharpness / 10)  # Normalize
    
    # Overall score (weighted average)
    overall_score = (size_score * 0.3 + brightness_score * 0.3 + sharpness_score * 0.4)
    
    return overall_score


def is_well_lit(frame, threshold=50):
    """
    Check if frame is well-lit enough for face recognition.
    
    Args:
        frame: BGR image
        threshold: Minimum average brightness
        
    Returns:
        bool: True if well-lit
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    mean_brightness = np.mean(gray)
    return mean_brightness >= threshold


def format_time_duration(seconds):
    """
    Format seconds into human-readable duration.
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        str: Formatted duration
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours}h {minutes}m {secs}s"
    elif minutes > 0:
        return f"{minutes}m {secs}s"
    else:
        return f"{secs}s"


def get_timestamp():
    """
    Get current timestamp string.
    
    Returns:
        str: Timestamp in YYYY-MM-DD HH:MM:SS format
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def generate_user_id(name):
    """
    Generate a user ID from name.
    
    Args:
        name: User's full name
        
    Returns:
        str: Generated user ID
    """
    # Remove spaces and convert to lowercase
    user_id = name.lower().replace(" ", "_")
    
    # Add timestamp for uniqueness
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    
    return f"{user_id}_{timestamp}"


def validate_user_id(user_id):
    """
    Validate user ID format.
    
    Args:
        user_id: User identifier
        
    Returns:
        bool: True if valid
    """
    # Basic validation: alphanumeric and underscores only
    import re
    pattern = r'^[a-zA-Z0-9_]+$'
    return bool(re.match(pattern, user_id))


def clear_screen():
    """
    Clear the terminal screen.
    """
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header(title):
    """
    Print a formatted header.
    
    Args:
        title: Header title
    """
    width = 60
    print("\n" + "=" * width)
    print(title.center(width))
    print("=" * width + "\n")


def print_separator():
    """
    Print a separator line.
    """
    print("-" * 60)
