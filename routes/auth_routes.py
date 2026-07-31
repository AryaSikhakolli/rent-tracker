import re
from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo.errors import DuplicateKeyError
from utils.db import get_collection

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@auth_bp.route("/signup", methods=["POST"])
def signup():
    data = request.json or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not name:
        return jsonify({"error": "Name is required"}), 400
    if not EMAIL_RE.match(email):
        return jsonify({"error": "A valid email is required"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    users = get_collection("users")

    doc = {
        "name": name,
        "email": email,
        "password_hash": generate_password_hash(password),
    }

    try:
        result = users.insert_one(doc)
    except DuplicateKeyError:
        return jsonify({"error": "An account with this email already exists"}), 409

    user_id = str(result.inserted_id)
    session["user_id"] = user_id
    session["user_name"] = name
    session.permanent = True

    return jsonify({"message": "Account created", "user": {"id": user_id, "name": name, "email": email}}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.json or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = get_collection("users").find_one({"email": email})
    if not user or not check_password_hash(user.get("password_hash", ""), password):
        return jsonify({"error": "Invalid email or password"}), 401

    user_id = str(user["_id"])
    session["user_id"] = user_id
    session["user_name"] = user.get("name", "")
    session.permanent = True

    return jsonify({
        "message": "Logged in",
        "user": {"id": user_id, "name": user.get("name", ""), "email": user.get("email", "")}
    })


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out"})


@auth_bp.route("/me", methods=["GET"])
def me():
    if "user_id" not in session:
        return jsonify({"authenticated": False}), 401
    return jsonify({
        "authenticated": True,
        "user": {"id": session["user_id"], "name": session.get("user_name", "")}
    })
