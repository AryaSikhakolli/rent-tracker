from flask import Blueprint, request, jsonify
from bson import ObjectId
from utils.db import get_collection
from utils.month_utils import get_three_month_info
from utils.status_utils import calculate_totals, get_cell_status
from utils.auth_utils import login_required, current_user_id

debit_bp = Blueprint("debit", __name__, url_prefix="/api/debit")


# ── Expenses ──────────────────────────────────────────────────────────────────

@debit_bp.route("/expenses", methods=["GET"])
@login_required
def list_expenses():
    uid = current_user_id()
    expenses = list(get_collection("expenses").find({"user_id": uid}))
    result = []
    months = get_three_month_info()

    for expense in expenses:
        eid = str(expense["_id"])
        expected = float(expense.get("expected_amount", 0))
        month_data = []

        for month in months:
            payments = list(get_collection("expense_payments").find({
                "expense_id": eid,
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
            "_id": eid,
            "expense_name": expense.get("expense_name", ""),
            "expected_amount": expected,
            "due_day": expense.get("due_day", 1),
            "months": month_data
        })

    return jsonify(result)


@debit_bp.route("/expenses", methods=["POST"])
@login_required
def add_expense():
    uid = current_user_id()
    data = request.json
    doc = {
        "user_id": uid,
        "expense_name": data.get("expense_name", "").strip(),
        "expected_amount": float(data.get("expected_amount", 0)),
        "due_day": int(data.get("due_day", 1))
    }
    result = get_collection("expenses").insert_one(doc)
    doc["_id"] = str(result.inserted_id)
    return jsonify(doc), 201


@debit_bp.route("/expenses/<expense_id>", methods=["PUT"])
@login_required
def update_expense(expense_id):
    uid = current_user_id()
    data = request.json
    update = {
        "expense_name": data.get("expense_name", "").strip(),
        "expected_amount": float(data.get("expected_amount", 0)),
        "due_day": int(data.get("due_day", 1))
    }
    get_collection("expenses").update_one(
        {"_id": ObjectId(expense_id), "user_id": uid}, {"$set": update}
    )
    return jsonify({"message": "Updated", "_id": expense_id})


@debit_bp.route("/expenses/<expense_id>", methods=["DELETE"])
@login_required
def delete_expense(expense_id):
    uid = current_user_id()
    get_collection("expenses").delete_one({"_id": ObjectId(expense_id), "user_id": uid})
    get_collection("expense_payments").delete_many({"expense_id": expense_id, "user_id": uid})
    return jsonify({"message": "Deleted"})


# ── Expense Payments ──────────────────────────────────────────────────────────

@debit_bp.route("/expense-payments/<expense_id>/<month_key>", methods=["GET"])
@login_required
def get_expense_payments(expense_id, month_key):
    uid = current_user_id()
    payments = list(get_collection("expense_payments").find({
        "expense_id": expense_id,
        "user_id": uid,
        "month_key": month_key
    }))
    for p in payments:
        p["_id"] = str(p["_id"])
    return jsonify(payments)


@debit_bp.route("/expense-payments", methods=["POST"])
@login_required
def add_expense_payment():
    uid = current_user_id()
    data = request.json
    doc = {
        "user_id": uid,
        "expense_id": data.get("expense_id"),
        "month_key": data.get("month_key"),
        "amount": float(data.get("amount", 0)),
        "date": data.get("date", ""),
        "note": data.get("note", "")
    }
    result = get_collection("expense_payments").insert_one(doc)
    doc["_id"] = str(result.inserted_id)
    return jsonify(doc), 201


@debit_bp.route("/expense-payments/<payment_id>", methods=["PUT"])
@login_required
def update_expense_payment(payment_id):
    uid = current_user_id()
    data = request.json
    update = {
        "amount": float(data.get("amount", 0)),
        "date": data.get("date", ""),
        "note": data.get("note", "")
    }
    get_collection("expense_payments").update_one(
        {"_id": ObjectId(payment_id), "user_id": uid}, {"$set": update}
    )
    return jsonify({"message": "Updated"})


@debit_bp.route("/expense-payments/<payment_id>", methods=["DELETE"])
@login_required
def delete_expense_payment(payment_id):
    uid = current_user_id()
    get_collection("expense_payments").delete_one({"_id": ObjectId(payment_id), "user_id": uid})
    return jsonify({"message": "Deleted"})
