# Quick Setup Guide

## 🚀 Getting Started in 3 Steps

### Step 1: Install Dependencies
```bash
pip install flask werkzeug
```

Or use the requirements file:
```bash
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
python app.py
```

### Step 3: Open Your Browser
Navigate to: **http://localhost:5000**

---

## 🧪 Testing the Application

### Test User Flows

#### 1. Create Test Accounts

**Student Account:**
- Go to Student → Sign Up
- Name: John Doe
- Email: student@test.com
- Password: password123

**College Account:**
- Go to College → Sign Up
- Name: ABC College
- Email: college@test.com
- Password: password123

**Staff Account (Created by College):**
- Login as College
- Go to "Add Staff"
- Name: Jane Smith
- Email: staff@test.com
- Password: password123

#### 2. Test Student Flow
1. Login as Student
2. Click "New Complaint"
3. Fill in title and description
4. Optionally upload a file
5. Submit complaint
6. Check dashboard for your complaint

#### 3. Test College Flow
1. Login as College
2. View all complaints in dashboard
3. See statistics (Pending/In Progress/Resolved)
4. Assign pending complaints to staff
5. Add new staff members

#### 4. Test Staff Flow
1. Login as Staff
2. View assigned complaints
3. Change complaint status from dropdown
4. Verify student gets notification

#### 5. Test Notifications
1. File a complaint as student
2. Login as college to see notification
3. Assign complaint to staff
4. Login as staff to see notification
5. Change status as staff
6. Login as student to see notification

#### 6. Test Password Reset
1. Click "Forgot Password" on any login page
2. Enter your email
3. Copy the generated reset link
4. Use the link to reset password
5. Login with new password

---

## 🗂️ File Structure Verification

Your project should have:

```
complaint_box/
├── app.py                      ✅ Main Flask application
├── database.db                 ⚠️ Auto-created on first run
├── requirements.txt            ✅ Python dependencies
├── README.md                   ✅ Full documentation
├── SETUP.md                    ✅ This file
├── .gitignore                  ✅ Git ignore rules
├── static/
│   ├── css/
│   │   └── styles.css         ✅ Custom styles
│   └── js/
│       └── scripts.js         ✅ Client-side logic
├── templates/
│   ├── base.html              ✅ Base template
│   ├── index.html             ✅ Home page
│   ├── student_*.html         ✅ Student templates (3 files)
│   ├── college_*.html         ✅ College templates (3 files)
│   ├── staff_*.html           ✅ Staff templates (3 files)
│   ├── add_staff.html         ✅ Staff management
│   ├── complaint_new.html     ✅ New complaint
│   ├── view_complaint.html    ✅ View complaint
│   ├── forgot_password.html   ✅ Password reset
│   └── reset_password.html    ✅ Reset confirmation
└── uploads/                    ⚠️ Auto-created for files
```

---

## ⚠️ Troubleshooting

### Import Errors
**Problem:** `ModuleNotFoundError: No module named 'flask'`
**Solution:** Run `pip install flask werkzeug`

### Port Already in Use
**Problem:** Port 5000 is already in use
**Solution:** Change port in `app.py` last line: `app.run(debug=True, port=5001)`

### Database Errors
**Problem:** Database locked errors
**Solution:** Make sure to close database connections properly (already implemented)

### File Upload Not Working
**Problem:** Files not uploading
**Solution:** 
1. Check `uploads/` folder exists
2. Verify file extension is allowed
3. Check file size limits

### Notifications Not Showing
**Problem:** Notification bell doesn't show count
**Solution:** 
1. Open browser console (F12)
2. Check for JavaScript errors
3. Verify `/notifications` endpoint returns JSON

---

## 📊 Default Database State

On first run, the database will be empty. You need to:

1. **Create a College account first** (colleges manage the system)
2. **Create Student accounts** to file complaints
3. **Create Staff accounts** through college dashboard

---

## 🔗 Quick Links

After running the app:
- **Home:** http://localhost:5000/
- **Student Login:** http://localhost:5000/student/login
- **College Login:** http://localhost:5000/college/login
- **Staff Login:** http://localhost:5000/staff/login

---

## 📝 Next Steps

1. Test all three user roles
2. Create sample complaints
3. Test the notification system
4. Try file uploads
5. Test password reset flow
6. Explore the responsive design on mobile

---

## 🎯 Success Checklist

- [ ] App runs without errors: `python app.py`
- [ ] Can register all three user types
- [ ] Can login to all dashboards
- [ ] Can file a complaint
- [ ] Can view complaints
- [ ] Can assign complaints (college)
- [ ] Can update status (staff)
- [ ] Notifications appear and clear
- [ ] File uploads work
- [ ] Password reset works
- [ ] UI is responsive on mobile

---

**Enjoy your ComplaintBox application! 🎉**

