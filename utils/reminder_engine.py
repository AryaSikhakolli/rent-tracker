from datetime import date
import calendar
from utils.db import get_collection
from utils.month_utils import get_three_months
from utils.status_utils import calculate_totals, get_cell_status


def check_reminders(user_id):
    """
    Check all credit and debit records for a specific user for pending payments.
    Returns list of reminder dicts.
    """
    reminders = []
    today = date.today()
    _, current, _ = get_three_months()
    year, month = current
    month_key = f"{year}-{month:02d}"

    # --- Credit reminders ---
    tenants = list(get_collection("tenants").find({"user_id": user_id}))
    for tenant in tenants:
        due_day = int(tenant.get("due_day", 1))
        expected = float(tenant.get("expected_rent", 0))

        try:
            due_date = date(year, month, due_day)
        except ValueError:
            last_day = calendar.monthrange(year, month)[1]
            due_date = date(year, month, min(due_day, last_day))

        if today > due_date:
            payments = list(get_collection("payments").find({
                "tenant_id": str(tenant["_id"]),
                "user_id": user_id,
                "month_key": month_key
            }))
            received = calculate_totals(payments)
            status = get_cell_status(received, expected)
            if status in ("red", "orange"):
                pending = expected - received
                reminders.append({
                    "type": "credit",
                    "name": f"{tenant.get('house_number')} - {tenant.get('tenant_name')}",
                    "pending": pending,
                    "message": f"{tenant.get('house_number')} - {tenant.get('tenant_name')}: Rs.{pending:,.0f} pending"
                })

    # --- Debit reminders ---
    expenses = list(get_collection("expenses").find({"user_id": user_id}))
    for expense in expenses:
        due_day = int(expense.get("due_day", 1))
        expected = float(expense.get("expected_amount", 0))

        try:
            due_date = date(year, month, due_day)
        except ValueError:
            last_day = calendar.monthrange(year, month)[1]
            due_date = date(year, month, min(due_day, last_day))

        if today > due_date:
            payments = list(get_collection("expense_payments").find({
                "expense_id": str(expense["_id"]),
                "user_id": user_id,
                "month_key": month_key
            }))
            received = calculate_totals(payments)
            status = get_cell_status(received, expected)
            if status in ("red", "orange"):
                pending = expected - received
                reminders.append({
                    "type": "debit",
                    "name": expense.get("expense_name"),
                    "pending": pending,
                    "message": f"{expense.get('expense_name')}: Rs.{pending:,.0f} pending"
                })

    return reminders
