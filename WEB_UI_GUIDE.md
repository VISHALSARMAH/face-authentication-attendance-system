# Web UI Quick Start Guide

## 🌐 Running the Web Interface Locally

### Option 1: Using the Start Script (Easiest)

```bash
./start.sh
```

Then open your browser to: **http://localhost:5000**

### Option 2: Manual Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

Then open your browser to: **http://localhost:5000**

---

## 🎯 Using the Web Interface

### 1. Register Tab
- Enter user details (name, email, department)
- Click "Start Camera"
- Position your face in the guide
- Click "Capture & Register"
- User is registered with face embedding

### 2. Attendance Tab
- Select action: "Punch In" or "Punch Out"
- Click "Start Camera"
- Position your face in the guide
- Click "Authenticate & Mark"
- Attendance is marked automatically

### 3. Records Tab
- View all registered users
- Click on a user to see their attendance history
- Search users by name, ID, or department
- View detailed attendance records with timestamps

---

## 📱 Features

✅ Real-time webcam capture
✅ Face detection and recognition
✅ User registration with auto-ID generation
✅ Punch in/out tracking
✅ Attendance history
✅ Responsive design
✅ Toast notifications
✅ Live statistics

---

## 🚀 Deploy to Vercel

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment instructions.

### Quick Deploy:

1. Install Vercel CLI:
   ```bash
   npm install -g vercel
   ```

2. Deploy:
   ```bash
   vercel
   ```

3. Follow the prompts and your app will be live!

---

## ⚠️ Important Notes

- Camera access requires HTTPS (works automatically on Vercel)
- Vercel has read-only filesystem (attendance won't persist)
- For production, consider platforms with persistent storage
- Test locally before deploying

---

## 🔧 Troubleshooting

**Camera not working?**
- Grant camera permissions in browser
- Ensure you're on HTTPS (localhost works too)
- Check browser compatibility

**Dependencies failing?**
- Make sure you have Python 3.8+
- Install system dependencies for dlib if needed
- On macOS: `brew install cmake`

---

For more details, see [DEPLOYMENT.md](DEPLOYMENT.md)
