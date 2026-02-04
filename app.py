import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, ProfileNote, User
from github_services import get_github_user
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///local_notes.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Database Setup Helper ---
# Since we changed models, we'll auto-recreate DB if tables are missing or just let user do it.
# Ideally, we should use migrations, but for this task, we will rebuild on first run if needed.
with app.app_context():
    db.create_all()

# --- Auth Routes ---
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('search'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return redirect(url_for('register'))
        
        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
        
    return render_template('auth/register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('search'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('search'))
        else:
            flash('Invalid username or password.', 'danger')
            
    return render_template('auth/login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('search'))

# --- Main Routes ---

@app.route('/', methods=['GET'])
def index():
    return redirect(url_for('search'))

@app.route('/search', methods=['GET', 'POST'])
def search():
    user_data = None
    existing_note = None
    error = None

    if request.method == 'POST':
        username = request.form.get('username')
        if username:
            result = get_github_user(username)
            if result['data']:
                user_data = result['data']
                # Check for existing note ONLY if user is logged in
                if current_user.is_authenticated:
                    note_entry = ProfileNote.query.filter_by(user_id=current_user.id, github_username=user_data['login']).first()
                    if note_entry:
                        existing_note = note_entry.private_note
            else:
                error = result['error']
                flash(error, 'danger')
    
    return render_template('search.html', user_data=user_data, existing_note=existing_note, error=error)

@app.route('/save_note', methods=['POST'])
@login_required
def save_note():
    username = request.form.get('username')
    note_content = request.form.get('note')
    
    if not username:
        flash("Username is missing!", 'danger')
        return redirect(url_for('search'))

    note_entry = ProfileNote.query.filter_by(user_id=current_user.id, github_username=username).first()
    
    if note_entry:
        note_entry.private_note = note_content
        flash(f"Note for {username} updated!", 'success')
    else:
        new_note = ProfileNote(user_id=current_user.id, github_username=username, private_note=note_content)
        db.session.add(new_note)
        flash(f"Note for {username} created!", 'success')
    
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Only show notes for the current user
    notes = ProfileNote.query.filter_by(user_id=current_user.id).order_by(ProfileNote.last_updated.desc()).all()
    return render_template('dashboard.html', notes=notes)

@app.route('/delete_note/<int:note_id>', methods=['POST'])
@login_required
def delete_note(note_id):
    note = ProfileNote.query.get_or_404(note_id)
    
    # Security check: ensure the note belongs to the current user
    if note.user_id != current_user.id:
        flash("You do not have permission to delete this note.", 'danger')
        return redirect(url_for('dashboard'))
        
    db.session.delete(note)
    db.session.commit()
    flash(f"Note for {note.github_username} deleted.", 'info')
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True)
