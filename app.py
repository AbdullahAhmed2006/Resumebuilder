import os, json, uuid
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
from flask_bcrypt import Bcrypt
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env'), override=True)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'cv-builder-secret-2026')

UPLOAD_FOLDER = os.path.join('static', 'uploads')
ALLOWED_EXT = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB

bcrypt = Bcrypt(app)

# ─── Database ────────────────────────────────────────────────────────────────

def get_db():
    """Get a DB connection — MySQL preferred, SQLite fallback."""
    try:
        import mysql.connector
        conn = mysql.connector.connect(
            host=os.environ.get('DB_HOST', 'localhost'),
            user=os.environ.get('DB_USER', 'root'),
            password=os.environ.get('DB_PASSWORD', ''),
            database=os.environ.get('DB_NAME', 'resume_builder'),
            autocommit=True,
            connection_timeout=3
        )
        return conn, 'mysql'
    except Exception:
        import sqlite3
        db_path = os.path.join(os.path.dirname(__file__), 'data.db')
        conn = sqlite3.connect(db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        _ensure_sqlite_tables(conn)
        return conn, 'sqlite'


def _ensure_sqlite_tables(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT NOT NULL,
            email    TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS resumes (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id           INTEGER NOT NULL,
            full_name         TEXT DEFAULT '',
            email             TEXT DEFAULT '',
            phone             TEXT DEFAULT '',
            address           TEXT DEFAULT '',
            linkedin          TEXT DEFAULT '',
            portfolio         TEXT DEFAULT '',
            career_summary    TEXT DEFAULT '',
            skills            TEXT DEFAULT '[]',
            education         TEXT DEFAULT '[]',
            experience        TEXT DEFAULT '[]',
            projects          TEXT DEFAULT '[]',
            certifications    TEXT DEFAULT '[]',
            profile_pic       TEXT DEFAULT '',
            selected_template TEXT DEFAULT 'modern1',
            updated_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )""")
    conn.commit()


def _row_to_dict(row, db_type):
    """Convert a DB row to a plain dict regardless of DB engine."""
    if row is None:
        return None
    if db_type == 'mysql':
        return row  # already a dict from query_one
    return dict(row)  # sqlite3.Row → dict


def query_one(sql, params=(), db_type='sqlite', conn=None):
    cur = conn.cursor()
    if db_type == 'mysql':
        sql = sql.replace('?', '%s')
    cur.execute(sql, params)
    row = cur.fetchone()
    if row is None:
        return None
    if db_type == 'mysql':
        cols = [d[0] for d in cur.description]
        return dict(zip(cols, row))
    return dict(row)  # sqlite3.Row supports dict()


def query_exec(sql, params=(), db_type='sqlite', conn=None):
    cur = conn.cursor()
    if db_type == 'mysql':
        sql = sql.replace('?', '%s')
    cur.execute(sql, params)
    if db_type == 'sqlite':
        conn.commit()
    return cur.lastrowid


def _jloads(val):
    """Safely decode a JSON column value to a Python list/dict."""
    if not val:
        return []
    if isinstance(val, (list, dict)):
        return val
    try:
        return json.loads(val)
    except Exception:
        return []


def _jdumps(val):
    if isinstance(val, str):
        return val
    return json.dumps(val, ensure_ascii=False)


def _decode_resume(resume):
    """Convert raw DB resume row into a fully decoded dict."""
    if not resume:
        return None
    r = dict(resume)
    r['skills']         = _jloads(r.get('skills'))
    r['education']      = _jloads(r.get('education'))
    r['experience']     = _jloads(r.get('experience'))
    r['projects']       = _jloads(r.get('projects'))
    r['certifications'] = _jloads(r.get('certifications'))
    return r

# ─── Helpers ─────────────────────────────────────────────────────────────────

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXT


def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


def get_current_resume():
    if 'user_id' not in session:
        return None
    conn, db_type = get_db()
    try:
        row = query_one(
            "SELECT * FROM resumes WHERE user_id = ? ORDER BY id DESC LIMIT 1",
            (session['user_id'],), db_type, conn
        )
        return _decode_resume(row)
    finally:
        conn.close()

# ─── Auth ────────────────────────────────────────────────────────────────────

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        name     = request.form.get('name', '').strip()
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        if not name or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('register.html')
        conn, db_type = get_db()
        try:
            existing = query_one("SELECT id FROM users WHERE email = ?", (email,), db_type, conn)
            if existing:
                flash('Email already registered. Please log in.', 'danger')
                return render_template('register.html')
            hashed = bcrypt.generate_password_hash(password).decode('utf-8')
            uid = query_exec(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, hashed), db_type, conn
            )
        finally:
            conn.close()
        session['user_id']   = uid
        session['user_name'] = name
        flash(f'Welcome, {name}! Fill in your CV details below.', 'success')
        return redirect(url_for('form'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        conn, db_type = get_db()
        try:
            user = query_one("SELECT * FROM users WHERE email = ?", (email,), db_type, conn)
        finally:
            conn.close()
        if user and bcrypt.check_password_hash(user['password'], password):
            session['user_id']   = user['id']
            session['user_name'] = user['name']
            flash(f"Welcome back, {user['name']}!", 'success')
            return redirect(url_for('form'))
        flash('Invalid email or password.', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

# ─── Pages ───────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/form', methods=['GET', 'POST'])
@login_required
def form():
    conn, db_type = get_db()
    try:
        if request.method == 'POST':
            # Handle photo upload
            profile_pic = request.form.get('existing_pic', '')
            file = request.files.get('profile_pic')
            if file and file.filename and allowed_file(file.filename):
                ext      = file.filename.rsplit('.', 1)[1].lower()
                filename = secure_filename(f"{uuid.uuid4()}.{ext}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                profile_pic = filename

            # Collect dynamic section counts from hidden fields
            edu_count  = int(request.form.get('edu_count',  0))
            exp_count  = int(request.form.get('exp_count',  0))
            proj_count = int(request.form.get('proj_count', 0))
            cert_count = int(request.form.get('cert_count', 0))

            skills = [s.strip() for s in request.form.getlist('skills[]') if s.strip()]

            education = []
            for i in range(edu_count):
                s = request.form.get(f'edu_school_{i}', '').strip()
                d = request.form.get(f'edu_degree_{i}', '').strip()
                if s or d:
                    education.append({
                        'school':  s,
                        'degree':  d,
                        'field':   request.form.get(f'edu_field_{i}', '').strip(),
                        'year':    request.form.get(f'edu_year_{i}', '').strip(),
                        'details': request.form.get(f'edu_details_{i}', '').strip(),
                    })

            experience = []
            for i in range(exp_count):
                t = request.form.get(f'exp_title_{i}', '').strip()
                c = request.form.get(f'exp_company_{i}', '').strip()
                if t or c:
                    experience.append({
                        'jobTitle':    t,
                        'company':     c,
                        'startDate':   request.form.get(f'exp_start_{i}', '').strip(),
                        'endDate':     request.form.get(f'exp_end_{i}', '').strip(),
                        'location':    request.form.get(f'exp_location_{i}', '').strip(),
                        'description': request.form.get(f'exp_desc_{i}', '').strip(),
                    })

            projects = []
            for i in range(proj_count):
                t = request.form.get(f'proj_title_{i}', '').strip()
                if t:
                    projects.append({
                        'title':       t,
                        'url':         request.form.get(f'proj_url_{i}', '').strip(),
                        'description': request.form.get(f'proj_desc_{i}', '').strip(),
                    })

            certifications = []
            for i in range(cert_count):
                n = request.form.get(f'cert_name_{i}', '').strip()
                if n:
                    certifications.append({
                        'name':         n,
                        'organization': request.form.get(f'cert_org_{i}', '').strip(),
                        'date':         request.form.get(f'cert_date_{i}', '').strip(),
                    })

            data = {
                'full_name':      request.form.get('full_name', '').strip(),
                'email':          request.form.get('email', '').strip(),
                'phone':          request.form.get('phone', '').strip(),
                'address':        request.form.get('address', '').strip(),
                'linkedin':       request.form.get('linkedin', '').strip(),
                'portfolio':      request.form.get('portfolio', '').strip(),
                'career_summary': request.form.get('career_summary', '').strip(),
                'skills':         _jdumps(skills),
                'education':      _jdumps(education),
                'experience':     _jdumps(experience),
                'projects':       _jdumps(projects),
                'certifications': _jdumps(certifications),
                'profile_pic':    profile_pic,
            }

            existing = query_one(
                "SELECT id FROM resumes WHERE user_id = ?",
                (session['user_id'],), db_type, conn
            )
            if existing:
                set_clause = ', '.join(f'{k} = ?' for k in data)
                vals = list(data.values()) + [session['user_id']]
                query_exec(
                    f"UPDATE resumes SET {set_clause} WHERE user_id = ?",
                    vals, db_type, conn
                )
            else:
                data['user_id'] = session['user_id']
                keys = ', '.join(data.keys())
                ph   = ', '.join(['?'] * len(data))
                query_exec(
                    f"INSERT INTO resumes ({keys}) VALUES ({ph})",
                    list(data.values()), db_type, conn
                )

            flash('CV saved! Now choose a template.', 'success')
            return redirect(url_for('templates_page'))

        # GET — load saved resume
        row = query_one(
            "SELECT * FROM resumes WHERE user_id = ? ORDER BY id DESC LIMIT 1",
            (session['user_id'],), db_type, conn
        )
        resume = _decode_resume(row)
    finally:
        conn.close()

    return render_template('form.html', resume=resume)


@app.route('/templates')
@login_required
def templates_page():
    return render_template('templates_page.html')


VALID_TEMPLATES = {
    'modern1', 'modern2', 'modern3', 'modern4', 'modern5',
    'professional1', 'professional2', 'professional3',
    'basic1', 'basic2'
}


@app.route('/cv/<template_name>')
@login_required
def view_cv(template_name):
    if template_name not in VALID_TEMPLATES:
        flash('Invalid template.', 'danger')
        return redirect(url_for('templates_page'))

    resume = get_current_resume()
    if not resume:
        flash('Please fill in your resume details first.', 'warning')
        return redirect(url_for('form'))

    # Persist selected template
    conn, db_type = get_db()
    try:
        query_exec(
            "UPDATE resumes SET selected_template = ? WHERE user_id = ?",
            (template_name, session['user_id']), db_type, conn
        )
    finally:
        conn.close()

    pic_url = None
    if resume.get('profile_pic'):
        pic_url = url_for('static', filename=f"uploads/{resume['profile_pic']}")

    return render_template(
        f'cv_{template_name}.html',
        resume=resume,
        pic_url=pic_url,
        template_name=template_name
    )


# ─── Run ─────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    port = int(os.environ.get('SERVER_PORT', 5000))
    print(f"\n{'='*52}")
    print(f"  CV Builder  ->  http://localhost:{port}")
    print(f"{'='*52}\n")
    app.run(debug=True, host='0.0.0.0', port=port)
