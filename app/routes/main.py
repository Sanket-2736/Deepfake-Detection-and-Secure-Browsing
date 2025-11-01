from flask import Blueprint, render_template

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@main_bp.route('/deepfake-detector')
def deepfake_detector_page():
    """Deepfake detector page"""
    return render_template('deepfake_detector.html')

@main_bp.route('/secure-browser')
def secure_browser_page():
    """Secure browser page"""
    return render_template('secure_browser.html')

@main_bp.route('/admin')
def admin_page():
    """Admin dashboard page"""
    return render_template('admin_dashboard.html')

@main_bp.route('/login')
def login_page():
    """Login page"""
    return render_template('login.html')

@main_bp.route('/signup')
def signup_page():
    """Signup page"""
    return render_template('signup.html')

