# ⚡ QUICK DEPLOY - Render.com

**Fastest way to get your ComplaintBox online!**

---

## 🚀 5-Minute Deploy to Render

### **Step 1: Push to GitHub**
```bash
cd C:\Users\obaid\OneDrive\Desktop\new

# Initialize git (if not done)
git init
git add .
git commit -m "Initial commit"

# Create repo on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/complaintbox.git
git push -u origin main
```

### **Step 2: Sign Up on Render**
1. Go to **https://render.com**
2. Click **"Get Started for Free"**
3. Sign up with **GitHub**

### **Step 3: Deploy**
1. Click **"New +"** → **"Web Service"**
2. Connect your GitHub repo
3. Enter configuration:
   - **Name**: `complaintbox`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
4. Click **"Advanced"** → **"Add Environment Variable"**
   - **Key**: `SECRET_KEY`
   - **Value**: Run this to generate: `python -c "import secrets; print(secrets.token_hex(32))"`
5. Click **"Create Web Service"**
6. Wait 5-10 minutes
7. **Done!** Your app is live!

---

## 🎯 Your App Will Be At:
```
https://complaintbox.onrender.com
```

---

## ✅ That's It!

Your ComplaintBox is now online and ready to use!

---

## 🧪 Test It
1. Open your Render URL
2. Sign up as a student
3. File a complaint
4. Everything works!

---

**Need help?** See `DEPLOY.md` for detailed instructions.

