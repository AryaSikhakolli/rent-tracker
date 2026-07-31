from flask import Flask, render_template, send_from_directory, redirect, url_for, session
from flask_cors import CORS
from datetime import timedelta
import os

from config import Config
from utils.db import ensure_indexes
from utils.auth_utils import page_login_required

from routes.auth_routes import auth_bp
from routes.credit_routes import credit_bp
from routes.debit_routes import debit_bp
from routes.dashboard_routes import dashboard_bp
from routes.export_routes import export_bp
from routes.notification_routes import notification_bp

app = Flask(__name__,
            template_folder="templates",
            static_folder="static")
app.config.from_object(Config)
app.permanent_session_lifetime = timedelta(days=30)
CORS(app, supports_credentials=True)

# Create MongoDB indexes (e.g. unique index on users.email) on startup
with app.app_context():
    ensure_indexes()

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(credit_bp)
app.register_blueprint(debit_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(export_bp)
app.register_blueprint(notification_bp)


@app.route("/")
@page_login_required
def index():
    return render_template("index.html")


@app.route("/login")
def login_page():
    if "user_id" in session:
        return redirect(url_for("index"))
    return render_template("login.html")


@app.route("/signup")
def signup_page():
    if "user_id" in session:
        return redirect(url_for("index"))
    return render_template("signup.html")


@app.route("/manifest.json")
def manifest():
    return send_from_directory("static", "manifest.json")


@app.route("/service-worker.js")
def service_worker():
    response = send_from_directory("static", "service-worker.js")
    response.headers["Content-Type"] = "application/javascript"
    response.headers["Service-Worker-Allowed"] = "/"
    return response


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=Config.DEBUG)
