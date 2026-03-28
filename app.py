from flask import Flask, render_template, request, redirect, session, flash, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
import os
import sys
from werkzeug.utils import secure_filename
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature


# ================= CONFIG =================
app = Flask(__name__)
app.secret_key = "super_secret_key"

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 3 * 1024 * 1024

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'swarna030204@gmail.com'
app.config['MAIL_PASSWORD'] = 'plik iibt tlhr jagw'

mail = Mail(app)
serializer = URLSafeTimedSerializer(app.secret_key)


# ================= DATABASE =================
def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    # USERS TABLE
    cur.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT DEFAULT 'admin',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        profile_pic TEXT,
        email TEXT
    )
    ''')

    # EMPLOYEE TABLE
    cur.execute('''
    CREATE TABLE IF NOT EXISTS employee (
        eid INTEGER PRIMARY KEY AUTOINCREMENT,
        ename TEXT NOT NULL,
        edept TEXT,
        esalary INTEGER,
        ephone TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        dept_id INTEGER
    )
     ''')
    

def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS contact (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        message TEXT
    )
    """)

    conn.commit()
    conn.close()

    


# ================= LOGIN REQUIRED =================
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please login first", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return wrapper


# ================= HOME =================
@app.route('/')
def home():
    return redirect(url_for('login'))


# ================= REGISTER =================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':

        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm = request.form.get('confirm_password')

        if not username or not email or not password or not confirm:
            flash("All fields are required", "danger")
            return redirect(url_for('register'))

        if password != confirm:
            flash("Passwords do not match", "danger")
            return redirect(url_for('register'))

        conn = get_db()
        cur = conn.cursor()

        cur.execute("SELECT id FROM users WHERE username=?", (username,))
        if cur.fetchone():
            flash("Username already exists", "warning")
            return redirect(url_for('register'))

        cur.execute("SELECT id FROM users WHERE email=?", (email,))
        if cur.fetchone():
            flash("Email already registered", "warning")
            return redirect(url_for('register'))

        hashed = generate_password_hash(password)

        cur.execute(
            "INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)",
            (username, email, hashed, 'admin')
        )

        conn.commit()
        cur.close()
        conn.close()

        flash("Registration successful! Please login.", "success")
        return redirect(url_for('login'))

    return render_template('register.html')


# ================= LOGIN =================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db()
        cur = conn.cursor()

        cur.execute("SELECT * FROM users WHERE username=?", (username,))
        user = cur.fetchone()

        cur.close()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']

            flash("Login successful", "success")
            return redirect(url_for('dashboard'))

        flash("Invalid credentials", "danger")

    return render_template('login.html')


# ================= LOGOUT =================
@app.route('/logout')
@login_required
def logout():
    session.clear()
    flash("Logged out successfully", "info")
    return redirect(url_for('login'))


# ================= DASHBOARD =================
@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM employee")
    total = cur.fetchone()[0]

    cur.close()
    conn.close()

    return render_template('dashboard.html', total_employees=total)


# ================= ADD EMPLOYEE =================
@app.route('/add_employee', methods=['GET', 'POST'])
@login_required
def add_employee():
    if request.method == 'POST':
        data = (
            request.form['ename'],
            request.form['edept'],
            request.form['esalary'],
            request.form['ephone']
        )

        conn = get_db()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO employee (ename, edept, esalary, ephone) VALUES (?,?,?,?)",
            data
        )
        conn.commit()

        cur.close()
        conn.close()

        flash("Employee added successfully", "success")
        return redirect(url_for('view_employee'))

    return render_template('add_employee.html')


# ================= VIEW EMPLOYEE =================
@app.route('/view_employee')
@login_required
def view_employee():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM employee")
    employees = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('view_employee.html', employees=employees)


# ================= EDIT EMPLOYEE =================
@app.route('/edit_employee/<int:eid>', methods=['GET', 'POST'])
@login_required
def edit_employee(eid):
    conn = get_db()
    cur = conn.cursor()

    if request.method == 'POST':
        cur.execute("""
            UPDATE employee 
            SET ename=?, edept=?, esalary=?, ephone=?
            WHERE eid=?
        """, (
            request.form['ename'],
            request.form['edept'],
            request.form['esalary'],
            request.form['ephone'],
            eid
        ))
        conn.commit()

        flash("Employee updated successfully", "success")
        return redirect(url_for('view_employee'))

    cur.execute("SELECT * FROM employee WHERE eid=?", (eid,))
    employee = cur.fetchone()

    cur.close()
    conn.close()

    return render_template('edit_employee.html', employee=employee)


# ================= DELETE EMPLOYEE =================
@app.route('/delete_employee/<int:eid>')
@login_required
def delete_employee(eid):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("DELETE FROM employee WHERE eid=?", (eid,))
    conn.commit()

    cur.close()
    conn.close()

    flash("Employee deleted", "warning")
    return redirect(url_for('view_employee'))


# ================= PROFILE =================
@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM users WHERE id=?", (session['user_id'],))
    user = cur.fetchone()

    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']

        file = request.files.get('profile_pic')
        filename = user['profile_pic']

        if file and file.filename != '':
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        cur.execute("""
            UPDATE users 
            SET username=?, email=?, profile_pic=? 
            WHERE id=?
        """, (username, email, filename, session['user_id']))

        conn.commit()

        flash("Profile updated successfully", "success")
        return redirect(url_for('profile'))

    cur.close()
    conn.close()

    return render_template('profile.html', user=user)


# ================= EDIT PROFILE =================
@app.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    conn = get_db()
    cur = conn.cursor()

    if request.method == 'POST':
        username = request.form['username']
        file = request.files['profile_pic']

        filename = None

        if file and file.filename != "":
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        if filename:
            cur.execute("""
                UPDATE users 
                SET username=?, profile_pic=?
                WHERE id=?
            """, (username, filename, session['user_id']))
        else:
            cur.execute("""
                UPDATE users 
                SET username=?
                WHERE id=?
            """, (username, session['user_id']))

        conn.commit()

        flash("Profile updated successfully", "success")
        return redirect(url_for('profile'))

    cur.execute("SELECT * FROM users WHERE id=?", (session['user_id'],))
    admin = cur.fetchone()

    cur.close()
    conn.close()

    return render_template('edit_profile.html', admin=admin)


# ================= CHANGE PASSWORD =================
@app.route('/change_password', methods=['POST'])
@login_required
def change_password():
    password = request.form['password']
    hashed = generate_password_hash(password)

    conn = get_db()
    cur = conn.cursor()

    cur.execute("UPDATE users SET password=? WHERE id=?",
                (hashed, session['user_id']))
    conn.commit()

    cur.close()
    conn.close()

    flash("Password updated successfully", "success")
    return redirect(url_for('profile'))


# ================= FORGOT PASSWORD =================
@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']

        conn = get_db()
        cur = conn.cursor()

        cur.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cur.fetchone()

        cur.close()
        conn.close()

        if user:
            token = serializer.dumps(email, salt='reset-password')
            reset_url = url_for('reset_password', token=token, _external=True)

            msg = Message(
                'Password Reset Request',
                sender=app.config['MAIL_USERNAME'],
                recipients=[email]
            )

            msg.body = f'Click this link to reset your password:\n{reset_url}'
            mail.send(msg)

            flash("Reset link sent to your email", "success")
        else:
            flash("Email not found", "danger")

    return render_template('forgot_password.html')


# ================= RESET PASSWORD =================
@app.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    try:
        email = serializer.loads(token, salt='reset-password', max_age=600)

    except SignatureExpired:
        flash("Link expired", "danger")
        return redirect(url_for('forgot_password'))

    except BadSignature:
        flash("Invalid link", "danger")
        return redirect(url_for('forgot_password'))

    if request.method == 'POST':
        password = request.form.get('password')
        confirm = request.form.get('confirm_password')

        if password != confirm:
            flash("Passwords do not match", "danger")
            return redirect(request.url)

        hashed = generate_password_hash(password)

        conn = get_db()
        cur = conn.cursor()

        cur.execute("UPDATE users SET password=? WHERE email=?",
                    (hashed, email))
        conn.commit()

        cur.close()
        conn.close()

        flash("Password updated successfully", "success")
        return redirect(url_for('login'))

    return render_template('reset_password.html')
# ================= STATIC =================
@app.route('/about')
def about():
    return render_template('about.html')
#================CONTACT===================

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        # Validation
        if not all([name, email, message]):
            flash("All fields are required!", "warning")
            return redirect(url_for('contact'))

        try:
            conn = sqlite3.connect('database.db')
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO contact (name, email, message) VALUES (?, ?, ?)",
                (name, email, message)
            )

            conn.commit()
            conn.close()

            flash("Message sent successfully!", "success")

        except Exception as e:
            flash(f"Error: {e}", "danger")

    return render_template('contact.html')


# ================= RUN =================
if __name__ == '__main__':
    init_db()
    app.run(debug=True)