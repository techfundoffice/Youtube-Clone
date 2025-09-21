# Flask Google OAuth integration for YouTube Clone
import os
from flask import Flask, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_required, current_user

app = Flask(__name__)

# Secure configuration - require SECRET_KEY in production
if not os.environ.get('SECRET_KEY'):
    # Generate a temporary key for development
    import secrets
    app.secret_key = secrets.token_hex(32)
    print("Warning: Using temporary SECRET_KEY. Set SECRET_KEY environment variable for production.")
else:
    app.secret_key = os.environ.get('SECRET_KEY')

# Secure session configuration
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)

# User model (define here to avoid circular imports)
from flask_login import UserMixin

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=False, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    def __repr__(self):
        return f'<User {self.username}>'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Import and register authentication blueprint after User model
from google_auth import create_google_auth_blueprint
google_auth = create_google_auth_blueprint(db, User)
app.register_blueprint(google_auth)

# Make current_user available in all templates
@app.context_processor
def inject_user():
    return dict(current_user=current_user)

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video-<int:video_id>')
def video_page(video_id):
    return render_template(f'video-{video_id}.html')

@app.route('/video-<int:video_id>.html')
def video_page_html(video_id):
    return render_template(f'video-{video_id}.html')

# Create database tables
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    # Only enable debug in development
    debug_mode = os.environ.get('FLASK_ENV') == 'development'
    app.run(host='0.0.0.0', port=5000, debug=debug_mode)