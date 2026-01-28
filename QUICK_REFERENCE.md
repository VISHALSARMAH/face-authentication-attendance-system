# Quick Reference Card

## 🚀 Getting Started (30 seconds)

```bash
cd "/Users/vishalsarmah/Desktop/Face Authentication Attendance System"
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python main.py
```

## 📱 Main Menu Options

| Option | Action | Description |
|--------|--------|-------------|
| 1 | Register New User | Capture face & create profile |
| 2 | Punch In | Mark attendance start |
| 3 | Punch Out | Mark attendance end |
| 4 | View Attendance Log | See records & reports |
| 5 | List All Users | Show registered users |
| 6 | Exit | Close application |

## ⌨️ Keyboard Shortcuts

### During Camera Capture
- `s` - Capture/Save face
- `q` - Quit/Cancel

### In Demo Test
- `q` - Quit test
- `s` - Save screenshot

## ✅ Quick Checklist for Best Results

### Registration
- [ ] Good lighting (face window or bright indoor)
- [ ] Face centered in frame
- [ ] Look directly at camera
- [ ] Wait for Quality Score > 50%
- [ ] Blink naturally 2-3 times
- [ ] Press 's' when ready

### Punch-In/Out
- [ ] Look at camera
- [ ] Blink naturally
- [ ] Keep face in frame
- [ ] Wait for recognition

## 🔧 Common Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run main application
python main.py

# Test camera & detection
python demo_test.py

# Check Python imports
python -c "import cv2, face_recognition; print('OK')"

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows
```

## 📁 Important Files

| File | Purpose |
|------|---------|
| `main.py` | Run this to start the system |
| `demo_test.py` | Test camera & face detection |
| `requirements.txt` | List of dependencies |
| `README.md` | Full documentation |
| `SETUP.md` | Installation guide |
| `TECHNICAL_DOCS.md` | ML/CV details |

## 🗂️ Data Locations

```
data/
├── embeddings/     # Face data (*.pkl)
├── users/          # User profiles (*.json)
└── attendance/     # Logs (attendance_YYYY-MM.csv)
```

## 🐛 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| "No module named 'cv2'" | `pip install opencv-python` |
| "No module named 'dlib'" | See SETUP.md for OS-specific install |
| "Cannot access camera" | Check permissions, close other apps |
| "No face detected" | Better lighting, face camera frontally |
| Face not recognized | Re-register with better quality |
| Slow performance | Already optimized, use better hardware |

## 📊 Expected Performance

| Metric | Value |
|--------|-------|
| Detection Speed | 30 FPS |
| Recognition Speed | 20 FPS |
| Accuracy (good conditions) | 95-99% |
| Min. Camera Resolution | 480p (720p recommended) |
| Max Users | 10,000+ |

## 🎯 Configuration Tips

### Adjust Recognition Sensitivity
Edit `main.py`:
```python
threshold=0.5  # Stricter (less false positives)
threshold=0.6  # Recommended (balanced)
threshold=0.7  # Lenient (less false negatives)
```

### Switch Detection Model
Edit `main.py`:
```python
model="hog"  # Fast (CPU), default
model="cnn"  # Accurate (GPU recommended)
```

### Change Camera
Edit `main.py`:
```python
cv2.VideoCapture(0)  # Default camera
cv2.VideoCapture(1)  # Alternative camera
```

## 📞 Where to Find Help

1. **Installation**: See [SETUP.md](SETUP.md)
2. **Usage**: See [README.md](README.md)
3. **Technical**: See [TECHNICAL_DOCS.md](TECHNICAL_DOCS.md)
4. **Errors**: Check troubleshooting sections
5. **Testing**: Run `python demo_test.py`

## 🔑 Key Concepts

- **Embedding**: 128-number representation of a face
- **Threshold**: Distance limit for same person (0.6)
- **EAR**: Eye Aspect Ratio (blink detection)
- **HOG**: Face detection method (fast)
- **Liveness**: Proving you're not a photo

## 💡 Pro Tips

1. **Better Accuracy**: Register in same lighting as authentication
2. **Faster Speed**: Lower camera resolution if slow
3. **More Security**: Lower threshold value
4. **Convenience**: Higher threshold value
5. **Re-register**: Every 6 months for best accuracy

## 🎓 Learning Path

1. ✅ Install and run demo test
2. ✅ Register yourself
3. ✅ Test punch-in/out
4. ✅ Read README.md (understand usage)
5. ✅ Read TECHNICAL_DOCS.md (understand how it works)
6. ✅ Modify configuration
7. ✅ Add custom features

## ⚡ One-Line Install (macOS/Linux)

```bash
cd "/Users/vishalsarmah/Desktop/Face Authentication Attendance System" && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt && python main.py
```

---

**Print this card for quick reference!**

*Version 1.0 | January 2026*
