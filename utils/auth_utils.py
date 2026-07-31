from functools import wraps
from flask import session, jsonify, redirect, url_for, request


def login_required(view_func):
    """Protects an API route. Returns 401 JSON if the user is not signed in."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Not authenticated"}), 401
        return view_func(*args, **kwargs)
    return wrapped


def page_login_required(view_func):
    """Protects an HTML page route. Redirects to /login if not signed in."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login_page"))
        return view_func(*args, **kwargs)
    return wrapped


def current_user_id():
    """Returns the logged-in user's id (string) or None."""
    return session.get("user_id")
