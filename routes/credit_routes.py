from flask import Blueprint, request, jsonify
from bson import ObjectId
from utils.db import get_collection
from utils.month_utils import get_three_month_info
from utils.status_utils import calculate_totals, get_cell_status
from utils.auth_utils import login_required, current_user_id

credit_bp = Blueprint("credit", __name__, url_prefix="/api/credit")


def _tenant_to_dict(t):
    t["_id"] = str(t["_id"])
    return t


# ── Tenants ──────────────────────────────────────────────────────────────────

@credit_bp.route("/tenants", methods=["GET"])
@login_required
def list_tenants():
    uid = current_user_id()
    tenants = list(get_collection("tenants").find({"user_id": uid}))
    result = []
    months = get_three_month_info()

    for tenant in tenants:
        tid = str(tenant["_id"])
        expected = float(tenant.get("expected_rent", 0))
        month_data = []

        for month in months:
            payments = list(get_collection("payments").find({
                "tenant_id": tid,
                "user_id": uid,
                "month_key": month["key"]
            }))
            received = calculate_totals(payments)
            status = get_cell_status(received, expected)
            month_data.append({
                "key": month["key"],
                "label": month["label"],
                "type": month["type"],
                "received": received,
                "status": status
            })

        result.append({
            "_id": tid,
            "house_number": tenant.get("house_number", ""),
            "tenant_name": tenant.get("tenant_name", ""),
            "expected_rent": expected,
            "due_day": tenant.get("due_day", 1),
            "months": month_data
        })

    return jsonify(result)


@credit_bp.route("/tenants", methods=["POST"])
@login_required
def add_tenant():
    uid = current_user_id()
    data = request.json
    doc = {
        "user_id": uid,
        "house_number": data.get("house_number", "").strip(),
        "tenant_name": data.get("tenant_name", "").strip(),
        "expected_rent": float(data.get("expected_rent", 0)),
        "due_day": int(data.get("due_day", 1))
    }
    result = get_collection("tenants").insert_one(doc)
    doc["_id"] = str(result.inserted_id)
    return jsonify(doc), 201


@credit_bp.route("/tenants/<tenant_id>", methods=["PUT"])
@login_required
def update_tenant(tenant_id):
    uid = current_user_id()
    data = request.json
    update = {
        "house_number": data.get("house_number", "").strip(),
        "tenant_name": data.get("tenant_name", "").strip(),
        "expected_rent": float(data.get("expected_rent", 0)),
        "due_day": int(data.get("due_day", 1))
    }
    get_collection("tenants").update_one(
        {"_id": ObjectId(tenant_id), "user_id": uid}, {"$set": update}
    )
    return jsonify({"message": "Updated", "_id": tenant_id})


@credit_bp.route("/tenants/<tenant_id>", methods=["DELETE"])
@login_required
def delete_tenant(tenant_id):
    uid = current_user_id()
    get_collection("tenants").delete_one({"_id": ObjectId(tenant_id), "user_id": uid})
    get_collection("payments").delete_many({"tenant_id": tenant_id, "user_id": uid})
    return jsonify({"message": "Deleted"})


# ── Payments ──────────────────────────────────────────────────────────────────

@credit_bp.route("/payments/<tenant_id>/<month_key>", methods=["GET"])
@login_required
def get_payments(tenant_id, month_key):
    uid = current_user_id()
    payments = list(get_collection("payments").find({
        "tenant_id": tenant_id,
        "user_id": uid,
        "month_key": month_key
    }))
    for p in payments:
        p["_id"] = str(p["_id"])
    return jsonify(payments)


@credit_bp.route("/payments", methods=["POST"])
@login_required
def add_payment():
    uid = current_user_id()
    data = request.json
    doc = {
        "user_id": uid,
        "tenant_id": data.get("tenant_id"),
        "month_key": data.get("month_key"),
        "amount": float(data.get("amount", 0)),
        "date": data.get("date", ""),
        "note": data.get("note", "")
    }
    result = get_collection("payments").insert_one(doc)
    doc["_id"] = str(result.inserted_id)
    return jsonify(doc), 201


@credit_bp.route("/payments/<payment_id>", methods=["PUT"])
@login_required
def update_payment(payment_id):
    uid = current_user_id()
    data = request.json
    update = {
        "amount": float(data.get("amount", 0)),
        "date": data.get("date", ""),
        "note": data.get("note", "")
    }
    get_collection("payments").update_one(
        {"_id": ObjectId(payment_id), "user_id": uid}, {"$set": update}
    )
    return jsonify({"message": "Updated"})


@credit_bp.route("/payments/<payment_id>", methods=["DELETE"])
@login_required
def delete_payment(payment_id):
    uid = current_user_id()
    get_collection("payments").delete_one({"_id": ObjectId(payment_id), "user_id": uid})
    return jsonify({"message": "Deleted"})
