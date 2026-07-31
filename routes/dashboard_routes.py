from flask import Blueprint, jsonify
from utils.db import get_collection
from utils.month_utils import get_three_month_info
from utils.status_utils import calculate_totals, get_cell_status
from utils.auth_utils import login_required, current_user_id
from datetime import date

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@dashboard_bp.route("/summary", methods=["GET"])
@login_required
def summary():
    uid = current_user_id()
    months = get_three_month_info()
    current_month = next(m for m in months if m["type"] == "current")
    mk = current_month["key"]

    # --- Credit Summary ---
    tenants = list(get_collection("tenants").find({"user_id": uid}))
    total_expected_credit = 0.0
    total_received_credit = 0.0

    for tenant in tenants:
        expected = float(tenant.get("expected_rent", 0))
        total_expected_credit += expected
        payments = list(get_collection("payments").find({
            "tenant_id": str(tenant["_id"]),
            "user_id": uid,
            "month_key": mk
        }))
        total_received_credit += calculate_totals(payments)

    # --- Debit Summary ---
    expenses = list(get_collection("expenses").find({"user_id": uid}))
    total_expected_debit = 0.0
    total_paid_debit = 0.0

    for expense in expenses:
        expected = float(expense.get("expected_amount", 0))
        total_expected_debit += expected
        payments = list(get_collection("expense_payments").find({
            "expense_id": str(expense["_id"]),
            "user_id": uid,
            "month_key": mk
        }))
        total_paid_debit += calculate_totals(payments)

    return jsonify({
        "month": current_month["label"],
        "credit": {
            "expected": total_expected_credit,
            "received": total_received_credit,
            "pending": max(0, total_expected_credit - total_received_credit)
        },
        "debit": {
            "expected": total_expected_debit,
            "paid": total_paid_debit,
            "pending": max(0, total_expected_debit - total_paid_debit)
        }
    })
