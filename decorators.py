# decorators.py
from functools import wraps
from flask import session, redirect, url_for, flash, request, jsonify

def login_required(f):
    """
    Ensures a user is logged in before accessing a view.
    Handles both regular and AJAX requests.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify(error='Authentication required. Please log in again.'), 401
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function