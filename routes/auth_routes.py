"""
Authentication Routes for GetOpinion Flask Application

This module handles user authentication including login, logout, and session management.
Implements session-based authentication with secure credentials.

Author: GetOpinion Development Team
Version: 1.0
"""

from flask import Blueprint, render_template, request, session, jsonify, redirect, url_for, flash
from utils.auth import login_required, is_authenticated
import logging

# Create authentication blueprint
auth_bp = Blueprint('auth', __name__)

# Configure logging
logger = logging.getLogger(__name__)

# Default admin credentials
DEFAULT_ADMIN_EMAIL = "admin@gmail.com"
DEFAULT_ADMIN_PASSWORD = "admin1234"


def authenticate_user(email, password):
    """
    Authenticate user with email and password
    
    Args:
        email (str): User email
        password (str): User password
        
    Returns:
        dict: Authentication result with success status and user info
    """
    try:
        # Check credentials against default admin account
        if email == DEFAULT_ADMIN_EMAIL and password == DEFAULT_ADMIN_PASSWORD:
            return {
                'success': True,
                'user': {
                    'email': email,
                    'role': 'admin',
                    'name': 'Administrator'
                }
            }
        else:
            return {
                'success': False,
                'message': 'Invalid email or password'
            }
    except Exception as e:
        logger.error(f"Authentication error: {str(e)}")
        return {
            'success': False,
            'message': 'Authentication system error'
        }


@auth_bp.route('/login', methods=['GET', 'POST'])
def login_page():
    """
    Handle login page display and form submission
    
    Returns:
        Template or JSON response
    """
    # If user is already authenticated, redirect to dashboard
    if is_authenticated():
        if request.is_json:
            return jsonify({
                'success': True,
                'message': 'Already authenticated',
                'redirect': '/'
            })
        return redirect(url_for('testing.home'))
    
    if request.method == 'GET':
        return render_template('login.html')
    
    
    elif request.method == 'POST':
        try:
            # Get form data
            email = request.form.get('email', '').strip().lower()
            password = request.form.get('password', '')
            remember = request.form.get('remember') == 'on'
            
            # Validate input
            if not email or not password:
                return jsonify({
                    'success': False,
                    'message': 'Email and password are required',
                    'field': 'email' if not email else 'password'
                }), 400
            
            # Authenticate user
            auth_result = authenticate_user(email, password)
            
            if auth_result['success']:
                # Set session data
                session['authenticated'] = True
                session['user_email'] = auth_result['user']['email']
                session['user_role'] = auth_result['user']['role']
                session['user_name'] = auth_result['user']['name']
                session.permanent = remember  # Remember session if checkbox was checked
                
                logger.info(f"User {email} logged in successfully")
                
                return jsonify({
                    'success': True,
                    'message': 'Login successful',
                    'redirect': '/',
                    'user': {
                        'email': auth_result['user']['email'],
                        'name': auth_result['user']['name'],
                        'role': auth_result['user']['role']
                    }
                })
            else:
                logger.warning(f"Failed login attempt for email: {email}")
                return jsonify({
                    'success': False,
                    'message': auth_result['message']
                }), 401
                
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            return jsonify({
                'success': False,
                'message': 'Login system error. Please try again.'
            }), 500


@auth_bp.route('/logout', methods=['GET', 'POST'])
@login_required
def logout():
    """
    Handle user logout
    
    Returns:
        Redirect to login page or JSON response
    """
    try:
        user_email = session.get('user_email', 'Unknown')
        
        # Clear session
        session.clear()
        
        logger.info(f"User {user_email} logged out successfully")
        
        if request.is_json:
            return jsonify({
                'success': True,
                'message': 'Logged out successfully',
                'redirect': '/login'
            })
        else:
            flash('You have been logged out successfully.', 'success')
            return redirect(url_for('auth.login_page'))
            
    except Exception as e:
        logger.error(f"Logout error: {str(e)}")
        if request.is_json:
            return jsonify({
                'success': False,
                'message': 'Logout error'
            }), 500
        else:
            flash('Error during logout.', 'error')
            return redirect(url_for('auth.login_page'))


@auth_bp.route('/api/auth/status')
def auth_status():
    """
    Get current authentication status
    
    Returns:
        JSON with authentication status and user info
    """
    if is_authenticated():
        return jsonify({
            'authenticated': True,
            'user': {
                'email': session.get('user_email'),
                'name': session.get('user_name'),
                'role': session.get('user_role')
            }
        })
    else:
        return jsonify({
            'authenticated': False,
            'message': 'Not authenticated'
        })


@auth_bp.route('/api/auth/check')
def auth_check():
    """
    Simple authentication check endpoint
    
    Returns:
        JSON with basic auth status
    """
    return jsonify({
        'authenticated': is_authenticated()
    })


# Error handlers for authentication blueprint
@auth_bp.errorhandler(401)
def unauthorized(error):
    """Handle unauthorized access"""
    if request.is_json:
        return jsonify({
            'success': False,
            'message': 'Unauthorized access',
            'redirect': '/login'
        }), 401
    else:
        flash('Please log in to access this page.', 'warning')
        return redirect(url_for('auth.login_page'))


@auth_bp.errorhandler(403)
def forbidden(error):
    """Handle forbidden access"""
    if request.is_json:
        return jsonify({
            'success': False,
            'message': 'Access forbidden'
        }), 403
    else:
        flash('You do not have permission to access this page.', 'error')
        return redirect(url_for('auth.login_page'))