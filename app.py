from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import sqlite3
import os
import secrets
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
import json
from typing import Optional, Dict, Any

# Firebase Admin (optional - enabled if credentials provided)
try:
    import firebase_admin
    from firebase_admin import credentials, messaging
    _firebase_available = True
except Exception:
    _firebase_available = False

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

# Configuration
UPLOAD_FOLDER = os.environ.get('UPLOAD_DIR', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['FIREBASE_VAPID_KEY'] = os.environ.get('FIREBASE_VAPID_KEY', '')

# Database path (supports Render persistent disk)
DB_PATH = os.environ.get('DB_PATH', 'database.db')

# Create uploads folder if it doesn't exist
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Initialize database
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            college_code TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS colleges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            college_code TEXT UNIQUE
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS hods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            college_id INTEGER,
            FOREIGN KEY (college_id) REFERENCES colleges(id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS staff (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            college_id INTEGER,
            hod_id INTEGER,
            FOREIGN KEY (college_id) REFERENCES colleges(id),
            FOREIGN KEY (hod_id) REFERENCES hods(id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            attachment TEXT,
            status TEXT DEFAULT 'Pending',
            student_id INTEGER,
            staff_id INTEGER,
            college_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id),
            FOREIGN KEY (staff_id) REFERENCES staff(id),
            FOREIGN KEY (college_id) REFERENCES colleges(id)
        )
    ''')

    # Tokens for Firebase Cloud Messaging
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fcm_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_type TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            token TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS hods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            college_id INTEGER,
            FOREIGN KEY (college_id) REFERENCES colleges(id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_type TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            is_read BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS password_resets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_type TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            token TEXT UNIQUE NOT NULL,
            expires_at TIMESTAMP NOT NULL
        )
    ''')
    
    conn.commit()
    conn.close()

init_db()

# Migration helper for existing databases
def check_and_migrate_db():
    """Check if database needs migration and add missing columns"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Check if colleges table has college_code column
        cursor.execute('PRAGMA table_info(colleges)')
        college_cols = [row[1] for row in cursor.fetchall()]
        if 'college_code' not in college_cols:
            # Add non-UNIQUE column first
            cursor.execute('ALTER TABLE colleges ADD COLUMN college_code TEXT')
            conn.commit()
        
        # Check if students table has college_code column
        cursor.execute('PRAGMA table_info(students)')
        student_cols = [row[1] for row in cursor.fetchall()]
        if 'college_code' not in student_cols:
            cursor.execute('ALTER TABLE students ADD COLUMN college_code TEXT')
            conn.commit()
            
    except sqlite3.OperationalError as e:
        # Column might already exist, ignore
        pass
    finally:
        conn.close()

check_and_migrate_db()

def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=30.0)
    conn.row_factory = sqlite3.Row
    return conn

# Initialize Firebase Admin SDK if credentials file is present
_firebase_app = None
def _init_firebase_if_possible():
    global _firebase_app
    if not _firebase_available or _firebase_app is not None:
        return
    cred_path = os.environ.get('FIREBASE_SERVICE_ACCOUNT', 'firebase_service_account.json')
    env_json = os.environ.get('FIREBASE_SERVICE_ACCOUNT_JSON')
    try:
        if env_json:
            cred = credentials.Certificate(json.loads(env_json))
            _firebase_app = firebase_admin.initialize_app(cred)
        elif os.path.exists(cred_path):
            cred = credentials.Certificate(cred_path)
            _firebase_app = firebase_admin.initialize_app(cred)
    except Exception:
        _firebase_app = None

_init_firebase_if_possible()

def send_push_notification(user_type: str, user_id: int, title: str, body: str, data: Optional[Dict[str, Any]] = None) -> bool:
    """Send FCM push notifications to all tokens registered for the given user.
    Returns True if at least one message was queued, False otherwise.
    """
    if not _firebase_available or _firebase_app is None:
        return False
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT token FROM fcm_tokens WHERE user_type = ? AND user_id = ?', (user_type, user_id))
    rows = cursor.fetchall()
    db.close()
    if not rows:
        return False
    success_any = False
    for row in rows:
        try:
            msg = messaging.Message(
                notification=messaging.Notification(title=title, body=body),
                data={**(data or {}), 'user_type': user_type},
                token=row['token'] if isinstance(row, sqlite3.Row) else row[0]
            )
            messaging.send(msg)
            success_any = True
        except Exception:
            # Ignore individual token failures
            pass
    return success_any

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def create_notification(user_type, user_id, message):
    db = get_db()
    cursor = db.cursor()
    cursor.execute('INSERT INTO notifications (user_type, user_id, message) VALUES (?, ?, ?)', 
                   (user_type, user_id, message))
    db.commit()
    db.close()

def ensure_hod_schema():
    """Ensure hods table and staff.hod_id column exist for older DBs"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute('''CREATE TABLE IF NOT EXISTS hods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            college_id INTEGER,
            FOREIGN KEY (college_id) REFERENCES colleges(id)
        )''')
        cursor.execute('PRAGMA table_info(staff)')
        staff_cols = [row[1] for row in cursor.fetchall()]
        if 'hod_id' not in staff_cols:
            cursor.execute('ALTER TABLE staff ADD COLUMN hod_id INTEGER')
        conn.commit()
    except sqlite3.OperationalError:
        pass
    finally:
        conn.close()

ensure_hod_schema()

def send_email(to_email, subject, html_content):
    api_key = os.environ.get('SENDGRID_API_KEY')
    if not api_key:
        return False
    try:
        sg = SendGridAPIClient(api_key)
        from_email = os.environ.get('SENDGRID_FROM_EMAIL', 'no-reply@complaintbox.local')
        message = Mail(from_email=from_email, to_emails=to_email, subject=subject, html_content=html_content)
        sg.send(message)
        return True
    except Exception:
        return False

# FCM token registration endpoint
@app.route('/fcm/register', methods=['POST'])
def register_fcm_token():
    if 'user_id' not in session or 'user_type' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    token = request.json.get('token') if request.is_json else request.form.get('token')
    if not token:
        return jsonify({'success': False, 'message': 'Token is required'}), 400
    db = get_db()
    cursor = db.cursor()
    try:
        # Ensure uniqueness; replace existing row with same token
        cursor.execute('DELETE FROM fcm_tokens WHERE token = ?', (token,))
        cursor.execute('INSERT INTO fcm_tokens (user_type, user_id, token) VALUES (?, ?, ?)',
                       (session['user_type'], session['user_id'], token))
        db.commit()
    finally:
        db.close()
    return jsonify({'success': True})

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/student/signup', methods=['GET', 'POST'])
def student_signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        college_code = request.form.get('college_code', '').upper()
        
        db = get_db()
        cursor = db.cursor()
        
        # Verify college_code exists
        if college_code:
            cursor.execute('SELECT id FROM colleges WHERE college_code = ?', (college_code,))
            college = cursor.fetchone()
            if not college:
                flash('Invalid college code! Please check and try again.', 'error')
                db.close()
                return render_template('student_signup.html')
        
        try:
            hashed_password = generate_password_hash(password)
            cursor.execute('INSERT INTO students (name, email, password, college_code) VALUES (?, ?, ?, ?)', 
                          (name, email, hashed_password, college_code))
            db.commit()
            flash('Account created successfully! Please login.', 'success')
            return redirect(url_for('student_login'))
        except sqlite3.IntegrityError:
            flash('Email already exists!', 'error')
        finally:
            db.close()
    
    return render_template('student_signup.html')

@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        db = get_db()
        cursor = db.cursor()
        
        cursor.execute('SELECT * FROM students WHERE email = ?', (email,))
        user = cursor.fetchone()
        db.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_type'] = 'student'
            session['user_email'] = user['email']
            session['college_code'] = user['college_code'] if 'college_code' in user.keys() else None
            return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid email or password!', 'error')
    
    return render_template('student_login.html')

@app.route('/student/dashboard')
def student_dashboard():
    if 'user_id' not in session or session['user_type'] != 'student':
        return redirect(url_for('student_login'))
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM complaints WHERE student_id = ? ORDER BY created_at DESC', 
                   (session['user_id'],))
    complaints = cursor.fetchall()
    db.close()
    
    return render_template('student_dashboard.html', complaints=complaints)

@app.route('/college/signup', methods=['GET', 'POST'])
def college_signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        db = get_db()
        cursor = db.cursor()
        
        try:
            hashed_password = generate_password_hash(password)
            # Generate unique college code
            college_code = ''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(6))
            
            # Ensure code is unique
            while True:
                cursor.execute('SELECT id FROM colleges WHERE college_code = ?', (college_code,))
                if cursor.fetchone() is None:
                    break
                college_code = ''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(6))
            
            cursor.execute('INSERT INTO colleges (name, email, password, college_code) VALUES (?, ?, ?, ?)', 
                          (name, email, hashed_password, college_code))
            db.commit()
            flash(f'Account created successfully! Your College Code is: {college_code}. Please save this code!', 'success')
            flash(f'Share this code with your students and staff to connect them to your college.', 'info')
            return redirect(url_for('college_login'))
        except sqlite3.IntegrityError as e:
            flash('Email or college code already exists!', 'error')
        finally:
            db.close()
    
    return render_template('college_signup.html')

@app.route('/college/login', methods=['GET', 'POST'])
def college_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        db = get_db()
        cursor = db.cursor()
        
        cursor.execute('SELECT * FROM colleges WHERE email = ?', (email,))
        user = cursor.fetchone()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_type'] = 'college'
            session['user_email'] = user['email']
            
            cursor.execute('SELECT * FROM staff WHERE college_id = ?', (user['id'],))
            staff_members = cursor.fetchall()
            
            cursor.execute('SELECT * FROM complaints ORDER BY created_at DESC')
            complaints = cursor.fetchall()
            
            db.close()
            
            return redirect(url_for('college_dashboard'))
        else:
            flash('Invalid email or password!', 'error')
            db.close()
    
    return render_template('college_login.html')

@app.route('/college/dashboard')
def college_dashboard():
    if 'user_id' not in session or session['user_type'] != 'college':
        return redirect(url_for('college_login'))
    
    db = get_db()
    cursor = db.cursor()
    
    # Get college code
    cursor.execute('SELECT college_code FROM colleges WHERE id = ?', (session['user_id'],))
    college_data = cursor.fetchone()
    college_code = college_data['college_code'] if college_data else None
    
    # Get staff members for this college
    cursor.execute('SELECT * FROM staff WHERE college_id = ?', (session['user_id'],))
    staff_members = cursor.fetchall()
    
    # Get complaints from students of this college only
    if college_code:
        cursor.execute('''
            SELECT c.* FROM complaints c
            JOIN students s ON c.student_id = s.id
            WHERE s.college_code = ?
            ORDER BY c.created_at DESC
        ''', (college_code,))
    else:
        cursor.execute('SELECT * FROM complaints ORDER BY created_at DESC')
    
    complaints = cursor.fetchall()
    
    # Get student names for complaints
    complaints_list = []
    for complaint in complaints:
        complaint_dict = dict(complaint)
        if complaint['student_id']:
            cursor.execute('SELECT name FROM students WHERE id = ?', (complaint['student_id'],))
            student = cursor.fetchone()
            complaint_dict['student_name'] = student['name'] if student else 'Unknown'
        else:
            complaint_dict['student_name'] = 'Unknown'
        complaints_list.append(complaint_dict)
    
    db.close()
    
    return render_template('college_dashboard.html', complaints=complaints_list, staff_members=staff_members, college_code=college_code)

@app.route('/college/add-hod', methods=['GET', 'POST'])
def add_hod():
    if 'user_id' not in session or session['user_type'] != 'college':
        return redirect(url_for('college_login'))
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        college_id = session['user_id']
        db = get_db()
        cursor = db.cursor()
        try:
            hashed_password = generate_password_hash(password)
            cursor.execute('INSERT INTO hods (name, email, password, college_id) VALUES (?, ?, ?, ?)',
                           (name, email, hashed_password, college_id))
            db.commit()
            flash('HOD added successfully!', 'success')
        except sqlite3.IntegrityError:
            flash('Email already exists!', 'error')
        finally:
            db.close()
    return render_template('add_hod.html')

@app.route('/staff/signup', methods=['GET', 'POST'])
def staff_signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        college_code = request.form.get('college_code', '').upper()
        college_id = None
        
        db = get_db()
        cursor = db.cursor()
        
        # Verify college_code and get college_id
        if college_code:
            cursor.execute('SELECT id FROM colleges WHERE college_code = ?', (college_code,))
            college = cursor.fetchone()
            if not college:
                flash('Invalid college code! Please check and try again.', 'error')
                db.close()
                return render_template('staff_signup.html')
            college_id = college['id']
        
        try:
            hashed_password = generate_password_hash(password)
            cursor.execute('INSERT INTO staff (name, email, password, college_id) VALUES (?, ?, ?, ?)', 
                          (name, email, hashed_password, college_id))
            db.commit()
            flash('Account created successfully! Please login.', 'success')
            return redirect(url_for('staff_login'))
        except sqlite3.IntegrityError:
            flash('Email already exists!', 'error')
        finally:
            db.close()
    
    return render_template('staff_signup.html')

@app.route('/staff/login', methods=['GET', 'POST'])
def staff_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        db = get_db()
        cursor = db.cursor()
        
        cursor.execute('SELECT * FROM staff WHERE email = ?', (email,))
        user = cursor.fetchone()
        db.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_type'] = 'staff'
            session['user_email'] = user['email']
            session['college_id'] = user['college_id']
            return redirect(url_for('staff_dashboard'))
        else:
            flash('Invalid email or password!', 'error')
    
    return render_template('staff_login.html')

@app.route('/hod/login', methods=['GET', 'POST'])
def hod_login():
    if request.method == 'POST':
        college_code = request.form.get('college_code', '').upper()
        email = request.form['email']
        password = request.form['password']
        db = get_db()
        cursor = db.cursor()
        college = None
        if college_code:
            cursor.execute('SELECT id FROM colleges WHERE college_code = ?', (college_code,))
            college = cursor.fetchone()
        if not college:
            db.close()
            flash('Invalid college code!', 'error')
            return render_template('hod_login.html')
        cursor.execute('SELECT * FROM hods WHERE email = ? AND college_id = ?', (email, college['id']))
        user = cursor.fetchone()
        db.close()
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_type'] = 'hod'
            session['user_email'] = user['email']
            session['college_id'] = user['college_id']
            return redirect(url_for('hod_dashboard'))
        else:
            flash('Invalid email or password!', 'error')
    return render_template('hod_login.html')

@app.route('/hod/dashboard')
def hod_dashboard():
    if 'user_id' not in session or session['user_type'] != 'hod':
        return redirect(url_for('hod_login'))
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM staff WHERE hod_id = ? ORDER BY name', (session['user_id'],))
    staff_members = cursor.fetchall()
    # Complaints assigned to the HOD's staff
    cursor.execute('''SELECT c.* FROM complaints c JOIN staff s ON c.staff_id = s.id WHERE s.hod_id = ? ORDER BY c.created_at DESC''',
                   (session['user_id'],))
    complaints = cursor.fetchall()
    db.close()
    return render_template('hod_dashboard.html', staff_members=staff_members, complaints=complaints)

@app.route('/hod/add-staff', methods=['GET', 'POST'])
def hod_add_staff():
    if 'user_id' not in session or session['user_type'] != 'hod':
        return redirect(url_for('hod_login'))
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        db = get_db()
        cursor = db.cursor()
        try:
            hashed_password = generate_password_hash(password)
            cursor.execute('INSERT INTO staff (name, email, password, college_id, hod_id) VALUES (?, ?, ?, ?, ?)',
                           (name, email, hashed_password, session['college_id'], session['user_id']))
            db.commit()
            flash('Staff added successfully!', 'success')
        except sqlite3.IntegrityError:
            flash('Email already exists!', 'error')
        finally:
            db.close()
    return render_template('add_staff.html')

@app.route('/staff/dashboard')
def staff_dashboard():
    if 'user_id' not in session or session['user_type'] != 'staff':
        return redirect(url_for('staff_login'))
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM complaints WHERE staff_id = ? ORDER BY created_at DESC', 
                   (session['user_id'],))
    complaints = cursor.fetchall()
    db.close()
    
    return render_template('staff_dashboard.html', complaints=complaints)

@app.route('/complaint/new', methods=['GET', 'POST'])
def complaint_new():
    if 'user_id' not in session or session['user_type'] != 'student':
        return redirect(url_for('student_login'))
    
    db = get_db()
    cursor = db.cursor()
    # Staff list limited to student's college
    staff_options = []
    if session.get('college_code'):
        cursor.execute('SELECT id FROM colleges WHERE college_code = ?', (session['college_code'],))
        college = cursor.fetchone()
        if college:
            cursor.execute('SELECT id, name FROM staff WHERE college_id = ? ORDER BY name', (college['id'],))
            staff_options = cursor.fetchall()

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        staff_id = request.form.get('staff_id')
        attachment = None
        
        if 'attachment' in request.files:
            file = request.files['attachment']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
                filename = timestamp + filename
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                attachment = filename
        
        # Resolve student's college by college_code
        college = None
        if session.get('college_code'):
            cursor.execute('SELECT id FROM colleges WHERE college_code = ? LIMIT 1', (session['college_code'],))
            college = cursor.fetchone()
        college_id = college['id'] if college else None
        
        cursor.execute('''INSERT INTO complaints (title, description, attachment, student_id, staff_id, college_id) 
                         VALUES (?, ?, ?, ?, ?, ?)''', 
                      (title, description, attachment, session['user_id'], staff_id, college_id))
        db.commit()
        complaint_id = cursor.lastrowid
        
        # Notify staff (and email) about new complaint
        if staff_id:
            create_notification('staff', staff_id, f'New complaint submitted: {title}')
            cursor.execute('SELECT email, name FROM staff WHERE id = ?', (staff_id,))
            staff = cursor.fetchone()
            if staff:
                send_email(staff['email'], f'New Complaint: {title}', f'<p>Dear {staff["name"]},</p><p>A new complaint has been submitted and assigned to you.</p><p><strong>Title:</strong> {title}</p><p><strong>Description:</strong> {description}</p>')
                # Push notification to assigned staff
                try:
                    send_push_notification('staff', int(staff_id), 'New Complaint Assigned', title, {'type': 'complaint_new'})
                except Exception:
                    pass
        
        db.close()
        
        flash('Complaint submitted successfully!', 'success')
        return redirect(url_for('student_dashboard'))
    
    db.close()
    return render_template('complaint_new.html', staff_options=staff_options)

@app.route('/complaint/<int:complaint_id>')
def view_complaint(complaint_id):
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM complaints WHERE id = ?', (complaint_id,))
    complaint = cursor.fetchone()
    
    if not complaint:
        flash('Complaint not found!', 'error')
        return redirect(url_for('index'))
    
    # Get student name
    if complaint['student_id']:
        cursor.execute('SELECT name FROM students WHERE id = ?', (complaint['student_id'],))
        student = cursor.fetchone()
        complaint = dict(complaint)
        complaint['student_name'] = student['name'] if student else 'Unknown'
    
    db.close()
    
    return render_template('view_complaint.html', complaint=complaint)

@app.route('/college/add-staff', methods=['GET', 'POST'])
def add_staff():
    if 'user_id' not in session or session['user_type'] != 'college':
        return redirect(url_for('college_login'))
    
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        college_id = session['user_id']
        
        db = get_db()
        cursor = db.cursor()
        
        try:
            hashed_password = generate_password_hash(password)
            cursor.execute('INSERT INTO staff (name, email, password, college_id) VALUES (?, ?, ?, ?)', 
                          (name, email, hashed_password, college_id))
            db.commit()
            flash('Staff added successfully!', 'success')
        except sqlite3.IntegrityError:
            flash('Email already exists!', 'error')
        finally:
            db.close()
    
    return render_template('add_staff.html')

@app.route('/complaint/assign', methods=['POST'])
def assign_complaint():
    if 'user_id' not in session or session['user_type'] != 'college':
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    complaint_id = request.json.get('complaint_id')
    staff_id = request.json.get('staff_id')
    
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute('UPDATE complaints SET staff_id = ?, status = ? WHERE id = ?', 
                   (staff_id, 'In Progress', complaint_id))
    
    # Get complaint details for notification
    cursor.execute('SELECT title FROM complaints WHERE id = ?', (complaint_id,))
    complaint = cursor.fetchone()
    
    db.commit()
    db.close()
    
    # Notify staff about assignment (after closing main connection)
    create_notification('staff', staff_id, f'You have been assigned a complaint: {complaint["title"]}')
    try:
        send_push_notification('staff', int(staff_id), 'Complaint Assigned', complaint["title"], {'type': 'complaint_assign', 'complaint_id': str(complaint_id)})
    except Exception:
        pass
    
    return jsonify({'success': True})

@app.route('/complaint/update-status', methods=['POST'])
def update_status():
    if 'user_id' not in session or session['user_type'] != 'staff':
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    complaint_id = request.json.get('complaint_id')
    status = request.json.get('status')
    
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute('UPDATE complaints SET status = ? WHERE id = ?', (status, complaint_id))
    
    # Get complaint details for notification
    cursor.execute('SELECT title, student_id FROM complaints WHERE id = ?', (complaint_id,))
    complaint = cursor.fetchone()
    
    db.commit()
    db.close()
    
    # Notify student about status change (after closing main connection)
    if complaint['student_id']:
        create_notification('student', complaint['student_id'], 
                           f'Your complaint "{complaint["title"]}" status changed to {status}')
        # Email student
        cursor2 = get_db()
        cur2 = cursor2.cursor()
        cur2.execute('SELECT email, name FROM students WHERE id = ?', (complaint['student_id'],))
        student = cur2.fetchone()
        cursor2.close()
        if student:
            send_email(student['email'], f'Complaint Status Updated: {complaint["title"]}', f'<p>Dear {student["name"]},</p><p>The status of your complaint "{complaint["title"]}" has been updated to <strong>{status}</strong>.</p>')
        try:
            send_push_notification('student', int(complaint['student_id']), 'Complaint Status Updated', f'{complaint["title"]}: {status}', {'type': 'complaint_status', 'complaint_id': str(complaint_id), 'status': status})
        except Exception:
            pass
    
    return jsonify({'success': True})

@app.route('/forgot-password/<user_type>', methods=['GET', 'POST'])
def forgot_password(user_type):
    if request.method == 'POST':
        email = request.form['email']
        db = get_db()
        cursor = db.cursor()
        
        table = user_type + 's'
        cursor.execute(f'SELECT id FROM {table} WHERE email = ?', (email,))
        user = cursor.fetchone()
        
        if user:
            token = secrets.token_urlsafe(32)
            expires_at = datetime.now() + timedelta(hours=1)
            
            cursor.execute('INSERT INTO password_resets (user_type, user_id, token, expires_at) VALUES (?, ?, ?, ?)',
                          (user_type, user['id'], token, expires_at))
            db.commit()
            
            # In production, send email with reset link
            reset_link = url_for('reset_password', token=token, user_type=user_type, _external=True)
            flash(f'Reset link generated. In production, this would be emailed to you. Link: {reset_link}', 'info')
        else:
            flash('Email not found!', 'error')
        
        db.close()
    
    return render_template('forgot_password.html', user_type=user_type)

@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute('SELECT user_type, user_id, expires_at FROM password_resets WHERE token = ?', (token,))
    reset_data = cursor.fetchone()
    
    if not reset_data or datetime.now() > datetime.fromisoformat(reset_data['expires_at']):
        flash('Invalid or expired reset token!', 'error')
        return redirect(url_for('index'))
    
    user_type = reset_data['user_type']
    user_id = reset_data['user_id']
    
    if request.method == 'POST':
        new_password = request.form['password']
        hashed_password = generate_password_hash(new_password)
        
        table = user_type + 's'
        cursor.execute(f'UPDATE {table} SET password = ? WHERE id = ?', (hashed_password, user_id))
        
        cursor.execute('DELETE FROM password_resets WHERE token = ?', (token,))
        db.commit()
        db.close()
        
        flash('Password reset successfully! Please login.', 'success')
        return redirect(url_for(f'{user_type}_login'))
    
    db.close()
    return render_template('reset_password.html', token=token)

@app.route('/notifications')
def get_notifications():
    if 'user_id' not in session or 'user_type' not in session:
        return jsonify([])
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''SELECT * FROM notifications 
                      WHERE user_type = ? AND user_id = ? 
                      ORDER BY created_at DESC LIMIT 10''', 
                   (session['user_type'], session['user_id']))
    notifications = cursor.fetchall()
    
    notifications_list = []
    for notif in notifications:
        notifications_list.append({
            'id': notif['id'],
            'message': notif['message'],
            'is_read': bool(notif['is_read']),
            'created_at': notif['created_at']
        })
    
    db.close()
    return jsonify(notifications_list)

@app.route('/notifications/mark-read', methods=['POST'])
def mark_notifications_read():
    if 'user_id' not in session or 'user_type' not in session:
        return jsonify({'success': False})
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''UPDATE notifications 
                      SET is_read = 1 
                      WHERE user_type = ? AND user_id = ?''', 
                   (session['user_type'], session['user_id']))
    db.commit()
    db.close()
    
    return jsonify({'success': True})

@app.route('/download/<filename>')
def download_file(filename):
    """Serve uploaded files"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('index'))

# Combined College + HOD Auth page
@app.route('/auth/college-hod')
def college_hod_auth():
    if 'user_id' in session:
        # Redirect based on role if already logged in
        role = session.get('user_type')
        if role == 'college':
            return redirect(url_for('college_dashboard'))
        if role == 'hod':
            return redirect(url_for('hod_dashboard'))
    return render_template('college_hod_auth.html')

# Debug route: send a test email to verify SendGrid configuration
@app.route('/debug/send-test-email')
def debug_send_test_email():
    to_email = request.args.get('to') or session.get('user_email')
    if not to_email:
        return jsonify({
            'success': False,
            'message': 'Provide ?to=email@example.com or login so your email is known.'
        }), 400
    api_present = bool(os.environ.get('SENDGRID_API_KEY'))
    subject = 'ComplaintBox Test Email'
    html = '<p>This is a test email from ComplaintBox. If you see this, SendGrid is working.</p>'
    sent = send_email(to_email, subject, html)
    return jsonify({
        'success': bool(sent),
        'sendgrid_api_key_present': api_present,
        'to': to_email
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)

