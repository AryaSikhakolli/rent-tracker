from flask import Blueprint, request, jsonify
from utils.db import get_collection
from utils.reminder_engine import check_reminders
from utils.auth_utils import login_required, current_user_id

notification_bp = Blueprint("notification", __name__, url_prefix="/api/notifications")


@notification_bp.route("/reminders", methods=["GET"])
@login_required
def get_reminders():
    reminders = check_reminders(current_user_id())
    return jsonify({
        "count": len(reminders),
        "reminders": reminders
    })


@notification_bp.route("/subscribe", methods=["POST"])
@login_required
def subscribe():
    """Save push subscription from browser."""
    uid = current_user_id()
    data = request.json
    subscription = data.get("subscription")
    if not subscription:
        return jsonify({"error": "No subscription data"}), 400

    col = get_collection("push_subscriptions")
    endpoint = subscription.get("endpoint", "")
    existing = col.find_one({"subscription.endpoint": endpoint, "user_id": uid})
    if not existing:
        col.insert_one({"subscription": subscription, "user_id": uid})
    return jsonify({"message": "Subscribed"}), 201


@notification_bp.route("/unsubscribe", methods=["POST"])
@login_required
def unsubscribe():
    uid = current_user_id()
    data = request.json
    endpoint = data.get("endpoint", "")
    get_collection("push_subscriptions").delete_one({"subscription.endpoint": endpoint, "user_id": uid})
    return jsonify({"message": "Unsubscribed"})
