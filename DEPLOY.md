# 🚀 Deploy ComplaintBox Online

This guide will help you deploy your ComplaintBox application to various cloud platforms.

---

## 📋 Quick Deployment Options

### **Option 1: Render (Recommended - Easiest)**
✅ Free tier available  
✅ Automatic HTTPS  
✅ Easy database setup  
✅ No credit card required  

### **Option 2: Railway**
✅ Free tier available  
✅ Simple deployment  
✅ Built-in database  

### **Option 3: PythonAnywhere**
✅ Free tier available  
✅ Good for beginners  
✅ Python-specific platform  

### **Option 4: Heroku**
⚠️ Requires credit card  
✅ Well-documented  
✅ Industry standard  

---

## 🎯 Option 1: Deploy to Render (RECOMMENDED)

### **Step-by-Step Guide**

#### **1. Prepare Your Repository**
```bash
# Initialize git if not already done
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit: ComplaintBox app"

# Push to GitHub
git remote add origin YOUR_GITHUB_REPO_URL
git push -u origin main
```

#### **2. Create Render Account**
1. Go to https://render.com
2. Sign up with GitHub
3. Click "New +" → "Web Service"

#### **3. Configure Deployment**
1. **Connect Repository**: Link your GitHub repo
2. **Service Details**:
   - **Name**: `complaintbox` (or your choice)
   - **Region**: Choose nearest to you
   - **Branch**: `main`
   - **Root Directory**: (leave empty)
3. **Build & Deploy**:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
4. **Environment Variables**:
   - Click "Advanced"
   - Add environment variable:
     - **Key**: `SECRET_KEY`
     - **Value**: Generate a random secret key (see below)

#### **4. Generate Secret Key**
```python
import secrets
print(secrets.token_hex(32))
```

Or online: https://randomkeygen.com/

#### **5. Deploy**
- Click "Create Web Service"
- Wait 5-10 minutes
- Your app will be live at: `https://your-app-name.onrender.com`

---

## 🎯 Option 2: Deploy to Railway

### **Step-by-Step Guide**

#### **1. Prepare Repository**
```bash
git init
git add .
git commit -m "Initial commit"
git push -u origin main
```

#### **2. Create Railway Account**
1. Go to https://railway.app
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub"

#### **3. Configure Deployment**
1. Select your repository
2. Railway will auto-detect Flask
3. Add environment variable:
   - **SECRET_KEY**: Generate using the method above
4. Click "Deploy"

Your app will be live in ~3-5 minutes!

---

## 🎯 Option 3: Deploy to PythonAnywhere

### **Step-by-Step Guide**

#### **1. Create Account**
1. Go to https://www.pythonanywhere.com
2. Sign up for free account
3. Verify email

#### **2. Upload Files**
```bash
# In PythonAnywhere console
cd /home/YOUR_USERNAME
mkdir complaintbox
cd complaintbox

# Use "Files" tab to upload all files
# Or use git:
git clone YOUR_GITHUB_REPO_URL .
```

#### **3. Set Up Virtual Environment**
```bash
# In Bash console
cd /home/YOUR_USERNAME/complaintbox
python3.10 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### **4. Configure Web App**
1. Go to "Web" tab
2. Click "Add a new web app"
3. Select "Flask" → Python 3.10
4. Enter path: `/home/YOUR_USERNAME/complaintbox/app.py`
5. Edit WSGI file to match your app
6. Click "Reload"

#### **5. Set Environment Variable**
In Web app settings:
- **SECRET_KEY**: Your generated secret

---

## 🎯 Option 4: Deploy to Heroku

### **Step-by-Step Guide**

#### **1. Install Heroku CLI**
```bash
# Download from: https://devcenter.heroku.com/articles/heroku-cli
```

#### **2. Login to Heroku**
```bash
heroku login
```

#### **3. Create Heroku App**
```bash
heroku create your-app-name
```

#### **4. Set Environment Variable**
```bash
heroku config:set SECRET_KEY=your-generated-secret-key
```

#### **5. Deploy**
```bash
git push heroku main
```

#### **6. Open App**
```bash
heroku open
```

---

## 🔐 Setting Up Environment Variables

### **Required Variable**
- **SECRET_KEY**: Secret key for Flask sessions

### **Generate Secret Key**
```python
# Run in Python console
import secrets
print(secrets.token_hex(32))
```

### **Platform-Specific Instructions**

#### **Render**
1. Dashboard → Your Service → Environment
2. Add: `SECRET_KEY` = `your-generated-key`

#### **Railway**
1. Dashboard → Your Project → Variables
2. Add: `SECRET_KEY` = `your-generated-key`

#### **PythonAnywhere**
1. Web tab → Web app settings
2. Environment variables section
3. Add: `SECRET_KEY` = `your-generated-key`

#### **Heroku**
```bash
heroku config:set SECRET_KEY=your-generated-key
```

---

## 📦 Files Required for Deployment

✅ `app.py` - Main application  
✅ `requirements.txt` - Dependencies  
✅ `Procfile` - Process configuration  
✅ `runtime.txt` - Python version  
✅ `.gitignore` - Git ignore rules  
✅ `templates/` - All HTML files  
✅ `static/` - CSS and JS files  

---

## ⚠️ Important Notes

### **Database (SQLite)**
- SQLite works for small apps
- For production with many users, consider:
  - PostgreSQL (Render, Railway)
  - MySQL (PythonAnywhere)
  - Heroku Postgres

### **File Uploads**
- Current setup stores files locally
- For production, use:
  - AWS S3
  - Cloudinary
  - Render/Heroku file storage

### **HTTPS**
- All platforms provide HTTPS automatically
- No additional configuration needed

---

## 🧪 Test Your Deployment

After deploying, test these features:

1. ✅ **Home page loads**
2. ✅ **Can sign up for all roles**
3. ✅ **Can login**
4. ✅ **Can file complaints**
5. ✅ **Can view dashboards**
6. ✅ **Notifications work**
7. ✅ **File uploads work**

---

## 📊 Platform Comparison

| Feature | Render | Railway | PythonAnywhere | Heroku |
|---------|--------|---------|----------------|--------|
| Free Tier | ✅ Yes | ✅ Yes | ✅ Yes | ⚠️ Limited |
| HTTPS | ✅ Auto | ✅ Auto | ✅ Auto | ✅ Auto |
| Database | ✅ Built-in | ✅ Built-in | ✅ MySQL | ✅ Postgres |
| Deploy Time | 5-10 min | 3-5 min | 5-10 min | 3-5 min |
| Ease of Use | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |

---

## 🆘 Troubleshooting

### **App Crashes on Deploy**
- Check logs for errors
- Verify `requirements.txt` is correct
- Ensure `Procfile` exists

### **Database Errors**
- SQLite might not work on some platforms
- Check platform documentation
- Consider upgrading to PostgreSQL

### **File Upload Issues**
- Local storage doesn't persist on cloud
- Implement cloud storage (S3, etc.)
- Or use platform-specific storage

### **Import Errors**
- Verify all dependencies in `requirements.txt`
- Check Python version matches `runtime.txt`

---

## 📚 Additional Resources

- **Render Docs**: https://render.com/docs
- **Railway Docs**: https://docs.railway.app
- **PythonAnywhere Help**: https://help.pythonanywhere.com
- **Heroku Dev Center**: https://devcenter.heroku.com

---

## 🎉 Next Steps

After deploying:

1. **Test thoroughly**
2. **Share your app URL**
3. **Monitor logs**
4. **Add custom domain** (optional)
5. **Set up backups**

---

**Your ComplaintBox is ready to go live! 🚀**

