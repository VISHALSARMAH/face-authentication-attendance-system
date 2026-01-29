# Deployment Guide - Vercel

## 🚀 Deploy to Vercel

This guide will help you deploy your Face Authentication Attendance System to Vercel.

---

## Prerequisites

- A [Vercel account](https://vercel.com/signup) (free tier works fine)
- [Vercel CLI](https://vercel.com/cli) installed (optional, but recommended)
- Git repository (GitHub, GitLab, or Bitbucket)

---

## Method 1: Deploy via Vercel Dashboard (Recommended for Beginners)

### Step 1: Push to Git Repository

1. Initialize git (if not already done):
   ```bash
   git init
   git add .
   git commit -m "Initial commit - Face Authentication System"
   ```

2. Create a new repository on GitHub/GitLab/Bitbucket

3. Push your code:
   ```bash
   git remote add origin <your-repo-url>
   git branch -M main
   git push -u origin main
   ```

### Step 2: Deploy on Vercel

1. Go to [vercel.com](https://vercel.com) and sign in
2. Click **"Add New Project"**
3. Import your Git repository
4. Vercel will auto-detect the Flask app
5. Configure project settings:
   - **Framework Preset:** Other
   - **Build Command:** (leave empty)
   - **Output Directory:** (leave empty)
   - **Install Command:** `pip install -r requirements.txt`

6. Click **"Deploy"**

### Step 3: Wait for Deployment

Vercel will:
- Install dependencies
- Build your project
- Deploy it to a URL like `https://your-project.vercel.app`

---

## Method 2: Deploy via Vercel CLI (Recommended for Advanced Users)

### Step 1: Install Vercel CLI

```bash
npm install -g vercel
```

### Step 2: Login to Vercel

```bash
vercel login
```

### Step 3: Deploy

Navigate to your project directory and run:

```bash
vercel
```

Follow the prompts:
- Set up and deploy? **Y**
- Which scope? Select your account
- Link to existing project? **N**
- What's your project's name? **face-attendance-system** (or your choice)
- In which directory is your code located? **./**
- Want to override settings? **N**

### Step 4: Production Deployment

After testing, deploy to production:

```bash
vercel --prod
```

---

## Important Notes

### ⚠️ Limitations with Vercel

**Vercel has some limitations for this type of application:**

1. **Serverless Functions Timeout:** Vercel functions have a 10-second timeout on the free tier
2. **File System:** Vercel's file system is read-only; you cannot save files permanently
3. **Camera Access:** Camera APIs work only on HTTPS (Vercel provides this automatically)

### 🔧 Recommended Alternatives for Production

For a production face recognition system with file uploads and storage, consider:

1. **Heroku** - Better for Python apps with file storage
2. **Railway** - Modern platform with persistent storage
3. **DigitalOcean App Platform** - Full-featured with database support
4. **AWS EC2 / Google Cloud Compute** - Full control over server

---

## Environment Variables (If Needed)

If you need to configure environment variables:

### Via Vercel Dashboard:
1. Go to your project on Vercel
2. Navigate to **Settings → Environment Variables**
3. Add variables as needed

### Via CLI:
```bash
vercel env add <variable-name>
```

---

## Custom Domain (Optional)

### Add Custom Domain:

1. Go to your project on Vercel Dashboard
2. Navigate to **Settings → Domains**
3. Add your domain
4. Update DNS settings as instructed by Vercel

---

## Troubleshooting

### Build Fails

**Issue:** Dependencies fail to install

**Solution:**
- Check `requirements.txt` for version conflicts
- Some packages (like `dlib`) may need system libraries
- Consider using pre-built wheels or Docker

### Camera Not Working

**Issue:** Camera permissions denied

**Solution:**
- Ensure you're accessing via HTTPS (Vercel provides this)
- Check browser permissions
- Modern browsers require HTTPS for camera access

### File Upload Issues

**Issue:** Cannot save user data

**Solution:**
- Vercel has read-only file system
- Use external storage (AWS S3, Cloudinary, etc.)
- Or switch to a platform with persistent storage

---

## Testing Your Deployment

After deployment, test these features:

1. ✅ **Homepage loads correctly**
2. ✅ **Camera access works** (HTTPS required)
3. ✅ **User registration** (note: won't persist on Vercel)
4. ✅ **Face authentication**
5. ✅ **Attendance records**

---

## Monitoring and Logs

### View Logs:

**Via Dashboard:**
1. Go to your project
2. Click on **Deployments**
3. Select a deployment
4. View **Function Logs**

**Via CLI:**
```bash
vercel logs
```

---

## Continuous Deployment

Vercel automatically deploys when you push to your Git repository:

1. Make changes to your code
2. Commit and push:
   ```bash
   git add .
   git commit -m "Update feature"
   git push
   ```
3. Vercel automatically builds and deploys

---

## Local Testing Before Deployment

Always test locally first:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py

# Open browser to http://localhost:5000
```

---

## Next Steps

1. ✅ Deploy to Vercel
2. ✅ Test all features
3. Consider migrating to a platform with persistent storage for production
4. Set up database for attendance records (PostgreSQL, MongoDB, etc.)
5. Implement authentication and user management
6. Add more advanced features

---

## Support

For issues or questions:
- Check [Vercel Documentation](https://vercel.com/docs)
- Review deployment logs
- Test locally first
- Consider alternative hosting for production

---

**Note:** For a production-ready face authentication system with persistent data storage, consider using platforms like Railway, Heroku, or cloud servers (AWS, GCP, Azure) instead of Vercel's serverless environment.
