# ComplaintBox - Full Stack Web Application

A production-ready complaint management system built with Flask (Python), featuring role-based dashboards, real-time notifications, file uploads, and a modern responsive UI.

## 🚀 Features

### **User Roles**
- **Students**: File complaints with attachments, track status, receive notifications
- **Colleges**: View all complaints, assign to staff, manage workflows
- **Staff**: Handle assigned complaints, update status, manage progress

### **Key Functionality**
- ✅ Separate authentication for each role (signup/login)
- ✅ Session-based secure authentication
- ✅ Forgot password & reset via tokenized email links
- ✅ File upload support (images, PDFs, documents)
- ✅ Real-time notification system with badge counters
- ✅ Color-coded status badges (Pending, In Progress, Resolved)
- ✅ Role-specific dashboards with different features
- ✅ Modern responsive UI with Tailwind CSS
- ✅ Smooth animations and transitions

## 📁 Project Structure

```
complaint_box/
│
├── app.py                      # Main Flask application
├── database.db                 # SQLite database (auto-created)
├── static/
│   ├── css/
│   │   └── styles.css         # Custom styling & animations
│   └── js/
│       └── scripts.js         # Client-side functionality
├── templates/
│   ├── base.html              # Base template with navbar
│   ├── index.html             # Home page
│   ├── student_signup.html    # Student registration
│   ├── student_login.html     # Student login
│   ├── student_dashboard.html # Student dashboard
│   ├── college_signup.html    # College registration
│   ├── college_login.html     # College login
│   ├── college_dashboard.html # College dashboard
│   ├── staff_signup.html      # Staff registration
│   ├── staff_login.html       # Staff login
│   ├── staff_dashboard.html   # Staff dashboard
│   ├── add_staff.html         # Add staff member
│   ├── complaint_new.html     # File new complaint
│   ├── view_complaint.html    # View complaint details
│   ├── forgot_password.html   # Forgot password
│   └── reset_password.html    # Reset password
├── uploads/                    # Uploaded files storage
└── README.md                   # This file
```

## 🗄️ Database Schema

The application uses SQLite with the following tables:

### **students**
- `id` (PRIMARY KEY)
- `name`, `email`, `password`

### **colleges**
- `id` (PRIMARY KEY)
- `name`, `email`, `password`

### **staff**
- `id` (PRIMARY KEY)
- `name`, `email`, `password`, `college_id` (FOREIGN KEY)

### **complaints**
- `id` (PRIMARY KEY)
- `title`, `description`, `attachment`
- `status` (Pending/In Progress/Resolved)
- `student_id`, `staff_id`, `college_id` (FOREIGN KEYS)
- `created_at` (TIMESTAMP)

### **notifications**
- `id` (PRIMARY KEY)
- `user_type`, `user_id`, `message`
- `is_read` (BOOLEAN), `created_at` (TIMESTAMP)

### **password_resets**
- `id` (PRIMARY KEY)
- `user_type`, `user_id`, `token`, `expires_at`

## 🛠️ Installation & Setup

### **Prerequisites**
- Python 3.7 or higher
- pip (Python package manager)

### **Install Dependencies**
```bash
pip install flask werkzeug
```

### **Run the Application**
```bash
python app.py
```

The application will automatically:
- Create the database file (`database.db`) if it doesn't exist
- Initialize all tables
- Start the Flask development server on `http://localhost:5000`

## 🎯 Usage Instructions

### **1. Getting Started**
1. Open your browser and navigate to `http://localhost:5000`
2. Click on the role you want to register for (Student/College/Staff)
3. Create an account using the signup page

### **2. Student Workflow**
- **Sign Up** → **Login** → **Dashboard**
- Click **"+ New Complaint"** to file a complaint
- Upload files/images if needed
- Track complaint status in your dashboard
- Receive notifications when status changes

### **3. College Workflow**
- **Sign Up** → **Login** → **Dashboard**
- View all student complaints with statistics
- **Assign** pending complaints to staff members
- Click **"Add Staff"** to create staff accounts
- Monitor overall complaint resolution progress

### **4. Staff Workflow**
- **Sign Up** → **Login** → **Dashboard** (or get assigned by college)
- View all assigned complaints
- **Update status** directly from the dashboard
- Students are automatically notified of status changes

### **5. Password Reset**
- Click **"Forgot Password"** on any login page
- Enter your email address
- A reset link will be generated (in production, this would be emailed)
- Use the tokenized link to set a new password

## 🎨 UI/UX Features

- **Modern Design**: Clean, professional interface with Tailwind CSS
- **Responsive Layout**: Works perfectly on desktop, tablet, and mobile
- **Color-Coded Status**: Visual badges for quick status identification
  - 🟡 Yellow: Pending
  - 🔵 Blue: In Progress
  - 🟢 Green: Resolved
- **Real-time Notifications**: Bell icon with unread count badge
- **Smooth Animations**: Hover effects, transitions, and fade-ins
- **Flash Messages**: User-friendly success/error alerts

## 📝 API Endpoints

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Home page |
| `/student/signup` | GET, POST | Student registration |
| `/student/login` | GET, POST | Student authentication |
| `/student/dashboard` | GET | Student dashboard |
| `/college/signup` | GET, POST | College registration |
| `/college/login` | GET, POST | College authentication |
| `/college/dashboard` | GET | College dashboard |
| `/staff/signup` | GET, POST | Staff registration |
| `/staff/login` | GET, POST | Staff authentication |
| `/staff/dashboard` | GET | Staff dashboard |
| `/complaint/new` | GET, POST | File new complaint |
| `/complaint/<id>` | GET | View complaint details |
| `/college/add-staff` | GET, POST | Add staff member |
| `/complaint/assign` | POST | Assign complaint (JSON) |
| `/complaint/update-status` | POST | Update complaint status (JSON) |
| `/forgot-password/<type>` | GET, POST | Password reset request |
| `/reset-password/<token>` | GET, POST | Reset password with token |
| `/notifications` | GET | Fetch notifications (JSON) |
| `/notifications/mark-read` | POST | Mark all as read (JSON) |
| `/logout` | GET | Logout and clear session |

## 🔒 Security Features

- Password hashing using Werkzeug
- Session-based authentication
- Secure file uploads with validation
- SQL injection prevention via parameterized queries
- Tokenized password reset links with expiration

## 🚧 Production Considerations

Before deploying to production, consider:

1. **Secret Key**: Change `app.secret_key` to a secure random value
2. **Database**: Consider migrating to PostgreSQL or MySQL for production
3. **Email**: Implement actual email sending for password resets
4. **File Storage**: Use cloud storage (S3, etc.) instead of local uploads
5. **HTTPS**: Enforce HTTPS for secure data transmission
6. **Rate Limiting**: Add rate limiting to prevent abuse
7. **Logging**: Implement proper logging and monitoring
8. **Environment Variables**: Use environment variables for sensitive config

## 📄 License

This project is open source and available for educational purposes.

## 🤝 Support

For issues or questions, please open an issue in the repository.

---

**Built with ❤️ using Flask, Tailwind CSS, and modern web technologies**

