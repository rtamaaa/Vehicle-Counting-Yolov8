"""
Authentication Module for Vehicle Counter Framework

This module provides user authentication and session management
for securing the dashboard and admin features.
"""

import os
import hashlib
from datetime import datetime, timedelta
from functools import wraps
from flask import session, request, redirect, url_for, flash, render_template, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

from ..database.db import db
from ..database.models import User


class AuthManager:
    """
    Authentication manager for handling user login/logout and session management.
    """
    
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize authentication with Flask app"""
        app.config['SESSION_TIMEOUT'] = 3600  # 1 hour
        app.config['LOGIN_REQUIRED'] = True
        
        # Create default admin user if not exists
        with app.app_context():
            self.create_default_admin()
    
    def create_default_admin(self):
        """Create default admin user"""
        try:
            admin = User.query.filter_by(username='admin').first()
            if not admin:
                admin = User(
                    username='admin',
                    email='admin@vehiclecounter.com',
                    password_hash=generate_password_hash('admin123'),
                    is_admin=True,
                    is_active=True
                )
                db.session.add(admin)
                db.session.commit()
                print("✅ Default admin user created: admin/admin123")
        except Exception as e:
            print(f"⚠️  Could not create default admin: {e}")
    
    @staticmethod
    def login_required(f):
        """Decorator to require login for routes"""
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                if request.is_json:
                    return jsonify({'error': 'Authentication required'}), 401
                return redirect(url_for('auth.login'))
            
            # Check session timeout
            if 'last_activity' in session:
                try:
                    last_activity = datetime.fromisoformat(session['last_activity'])
                except Exception:
                    last_activity = datetime.now() - timedelta(hours=2)
                if datetime.now() > last_activity + timedelta(hours=1):
                    session.clear()
                    if request.is_json:
                        return jsonify({'error': 'Session expired'}), 401
                    flash('Session expired. Please login again.', 'warning')
                    return redirect(url_for('auth.login'))
            
            session['last_activity'] = datetime.now().isoformat()
            return f(*args, **kwargs)
        return decorated_function
    
    @staticmethod
    def admin_required(f):
        """Decorator to require admin privileges"""
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('auth.login'))
            
            user = User.query.get(session['user_id'])
            if not user or not user.is_admin:
                flash('Admin privileges required.', 'error')
                return redirect(url_for('dashboard'))
            
            return f(*args, **kwargs)
        return decorated_function
    
    @staticmethod
    def login_user(username, password):
        """Authenticate user and create session"""
        user = User.query.filter_by(username=username).first()
        
        if user and user.is_active and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['is_admin'] = user.is_admin
            session['last_activity'] = datetime.now().isoformat()
            
            # Update last login
            user.last_login = datetime.now()
            db.session.commit()
            
            return True, user
        
        return False, None
    
    @staticmethod
    def logout_user():
        """Clear user session"""
        session.clear()
    
    @staticmethod
    def get_current_user():
        """Get current logged in user"""
        if 'user_id' in session:
            return User.query.get(session['user_id'])
        return None


def create_auth_routes(app):
    """Create authentication routes"""
    from flask import Blueprint
    
    auth_bp = Blueprint('auth', __name__, url_prefix='/auth')
    
    @auth_bp.route('/login', methods=['GET', 'POST'])
    def login():
        """Login page and handler"""
        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')
            
            if not username or not password:
                flash('Username and password are required.', 'error')
                return render_template('auth/login.html')
            
            success, user = AuthManager.login_user(username, password)
            
            if success:
                flash(f'Welcome back, {user.username}!', 'success')
                next_page = request.args.get('next')
                if next_page:
                    return redirect(next_page)
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password.', 'error')
        
        return render_template('auth/login.html')
    
    @auth_bp.route('/logout')
    def logout():
        """Logout handler"""
        AuthManager.logout_user()
        flash('You have been logged out successfully.', 'info')
        return redirect(url_for('auth.login'))
    
    @auth_bp.route('/profile')
    @AuthManager.login_required
    def profile():
        """User profile page"""
        user = AuthManager.get_current_user()
        return render_template('auth/profile.html', user=user)
    
    app.register_blueprint(auth_bp)
    return auth_bp