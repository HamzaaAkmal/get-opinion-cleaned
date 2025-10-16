"""
Authentication utilities module
Provides authentication decorators and helper functions
"""

from functools import wraps
from flask import session, request, jsonify, redirect, url_for, flash


def login_required(f):
    """
    Decorator to require login for protected routes
    
    Args:
        f: Function to wrap
        
    Returns:
        Decorated function that checks authentication
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_authenticated():
            if request.is_json:
                return jsonify({
                    'success': False,
                    'message': 'Authentication required',
                    'redirect': '/login'
                }), 401
            else:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('auth.login_page'))
        return f(*args, **kwargs)
    return decorated_function


def is_authenticated():
    """
    Check if user is authenticated
    
    Returns:
        bool: True if user is logged in, False otherwise
    """
    return session.get('authenticated', False) and session.get('user_email')