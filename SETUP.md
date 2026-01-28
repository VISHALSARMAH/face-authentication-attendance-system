# Quick Setup Guide

## 🚀 Installation Steps

### 1. Navigate to Project Directory
```bash
cd "/Users/vishalsarmah/Desktop/Face Authentication Attendance System"
```

### 2. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows
```

### 3. Install Dependencies

**Option A: Standard Installation (Recommended)**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Option B: If dlib Installation Fails**

For macOS:
```bash
brew install cmake
brew install boost
pip install dlib
pip install face-recognition
pip install opencv-python opencv-contrib-python numpy pandas scipy imutils Pillow python-dateutil
```

For Ubuntu/Linux:
```bash
sudo apt-get update
sudo apt-get install build-essential cmake
sudo apt-get install libopenblas-dev liblapack-dev
sudo apt-get install libx11-dev libgtk-3-dev
pip install dlib
pip install -r requirements.txt
```

For Windows:
```bash
# Install via Conda (easier)
conda install -c conda-forge dlib
pip install face-recognition opencv-python numpy pandas
```

### 4. Verify Installation
```bash
python -c "import cv2, face_recognition, dlib, numpy, pandas; print('✓ All packages installed successfully!')"
```

### 5. Run the Application
```bash
python main.py
```

## 📋 Quick Test

### Test 1: Register a User
1. Run `python main.py`
2. Select option `1` (Register New User)
3. Enter name: "Test User"
4. Press Enter to auto-generate ID
5. Follow camera instructions
6. Blink 2-3 times naturally
7. Press `s` when ready

### Test 2: Punch In
1. Select option `2` (Punch In)
2. Look at camera and blink
3. System should recognize you and record punch-in

### Test 3: View Attendance
1. Select option `4` (View Attendance Log)
2. Select option `2` (View all attendance)
3. See your attendance record

## 🔧 Common Issues

### Issue: "No module named 'dlib'"
**Solution**: Follow Option B installation above for your OS

### Issue: "Cannot access camera"
**Solution**: 
- Check camera permissions in System Preferences (macOS)
- Try different camera: Change `cv2.VideoCapture(0)` to `(1)` in code
- Close other apps using camera

### Issue: "No face detected"
**Solution**:
- Improve lighting
- Move closer to camera
- Ensure face is frontal

### Issue: Slow performance
**Solution**:
- Already optimized with HOG (fast detection)
- If still slow, reduce frame size in code

## 📁 Project Structure

```
Face Authentication Attendance System/
├── main.py                  # Run this to start
├── requirements.txt         # Dependencies
├── README.md               # Full documentation
├── SETUP.md                # This file
├── data/
│   ├── embeddings/         # Face data (created automatically)
│   ├── users/              # User profiles (created automatically)
│   └── attendance/         # Attendance logs (created automatically)
└── src/
    ├── __init__.py
    ├── face_detector.py    # Face detection
    ├── face_recognizer.py  # Face recognition
    ├── liveness_detector.py # Anti-spoofing
    ├── attendance_manager.py # Attendance tracking
    └── utils.py            # Helper functions
```

## 🎯 Next Steps

1. ✅ Install dependencies
2. ✅ Run `python main.py`
3. ✅ Register yourself
4. ✅ Test punch-in/punch-out
5. 📖 Read full [README.md](README.md) for advanced usage

## 💡 Tips

- **Good Lighting**: Face camera towards window or bright light
- **Steady Position**: Keep head relatively still
- **Natural Blinks**: Don't force rapid blinking
- **Quality Score**: Wait for 50%+ before capturing
- **One Face**: Ensure only one person in frame

---

Need help? Check the [Troubleshooting](README.md#troubleshooting) section in README.md
