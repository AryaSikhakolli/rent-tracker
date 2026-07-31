import os
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime

from utils.db import get_collection
from utils.month_utils import get_three_month_info
from utils.status_utils import calculate_totals, get_cell_status

STATUS_FILLS = {
    "green":  PatternFill("solid", fgColor="4CAF50"),
    "orange": PatternFill("solid", fgColor="FF9800"),
    "red":    PatternFill("solid", fgColor="F44336"),
}

HEADER_FILL = PatternFill("solid", fgColor="2C3E50")
HEADER_FONT = Font(color="FFFFFF", bold=True)
THIN_BORDER = Border(
    left=Side(style="thin"), right=Side(style="thin"),
    top=Side(style="thin"),  bottom=Side(style="thin")
)
CENTER = Alignment(horizontal="center", vertical="center")


def _apply_border_and_align(cell):
    cell.border = THIN_BORDER
    cell.alignment = CENTER


def export_credit(filepath, user_id):
    wb = Workbook()
    ws = wb.active
    ws.title = "Credit - Rent Received"

    months = get_three_month_info()
    headers = ["House Number", "Tenant Name", "Expected Rent (Rs.)"] + \
              [m["label"] for m in months]

    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        _apply_border_and_align(cell)

    tenants = list(get_collection("tenants").find({"user_id": user_id}))
    for row_idx, tenant in enumerate(tenants, 2):
        tid = str(tenant["_id"])
        expected = float(tenant.get("expected_rent", 0))

        ws.cell(row=row_idx, column=1, value=tenant.get("house_number", "")).border = THIN_BORDER
        ws.cell(row=row_idx, column=2, value=tenant.get("tenant_name", "")).border = THIN_BORDER
        ws.cell(row=row_idx, column=3, value=expected).border = THIN_BORDER

        for col_idx, month in enumerate(months, 4):
            payments = list(get_collection("payments").find({
                "tenant_id": tid,
                "user_id": user_id,
                "month_key": month["key"]
            }))
            received = calculate_totals(payments)
            status = get_cell_status(received, expected)
            cell = ws.cell(row=row_idx, column=col_idx, value=received)
            cell.fill = STATUS_FILLS[status]
            cell.font = Font(color="FFFFFF", bold=True)
            _apply_border_and_align(cell)

    for col in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(col)].width = 20

    wb.save(filepath)


def export_debit(filepath, user_id):
    wb = Workbook()
    ws = wb.active
    ws.title = "Debit - Expenses"

    months = get_three_month_info()
    headers = ["Expense Name", "Expected Amount (Rs.)"] + \
              [m["label"] for m in months]

    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        _apply_border_and_align(cell)

    expenses = list(get_collection("expenses").find({"user_id": user_id}))
    for row_idx, expense in enumerate(expenses, 2):
        eid = str(expense["_id"])
        expected = float(expense.get("expected_amount", 0))

        ws.cell(row=row_idx, column=1, value=expense.get("expense_name", "")).border = THIN_BORDER
        ws.cell(row=row_idx, column=2, value=expected).border = THIN_BORDER

        for col_idx, month in enumerate(months, 3):
            payments = list(get_collection("expense_payments").find({
                "expense_id": eid,
                "user_id": user_id,
                "month_key": month["key"]
            }))
            received = calculate_totals(payments)
            status = get_cell_status(received, expected)
            cell = ws.cell(row=row_idx, column=col_idx, value=received)
            cell.fill = STATUS_FILLS[status]
            cell.font = Font(color="FFFFFF", bold=True)
            _apply_border_and_align(cell)

    for col in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(col)].width = 22

    wb.save(filepath)


def export_complete(filepath, user_id):
    wb = Workbook()
    months = get_three_month_info()

    # --- Credit Sheet ---
    ws1 = wb.active
    ws1.title = "Credit"
    headers = ["House Number", "Tenant Name", "Expected Rent (Rs.)"] + \
              [m["label"] for m in months]
    for col, h in enumerate(headers, 1):
        cell = ws1.cell(row=1, column=col, value=h)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        _apply_border_and_align(cell)

    tenants = list(get_collection("tenants").find({"user_id": user_id}))
    for row_idx, tenant in enumerate(tenants, 2):
        tid = str(tenant["_id"])
        expected = float(tenant.get("expected_rent", 0))
        ws1.cell(row=row_idx, column=1, value=tenant.get("house_number", "")).border = THIN_BORDER
        ws1.cell(row=row_idx, column=2, value=tenant.get("tenant_name", "")).border = THIN_BORDER
        ws1.cell(row=row_idx, column=3, value=expected).border = THIN_BORDER
        for col_idx, month in enumerate(months, 4):
            payments = list(get_collection("payments").find({
                "tenant_id": tid, "user_id": user_id, "month_key": month["key"]
            }))
            received = calculate_totals(payments)
            status = get_cell_status(received, expected)
            cell = ws1.cell(row=row_idx, column=col_idx, value=received)
            cell.fill = STATUS_FILLS[status]
            cell.font = Font(color="FFFFFF", bold=True)
            _apply_border_and_align(cell)

    for col in range(1, len(headers) + 1):
        ws1.column_dimensions[get_column_letter(col)].width = 20

    # --- Debit Sheet ---
    ws2 = wb.create_sheet(title="Debit")
    headers2 = ["Expense Name", "Expected Amount (Rs.)"] + \
               [m["label"] for m in months]
    for col, h in enumerate(headers2, 1):
        cell = ws2.cell(row=1, column=col, value=h)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        _apply_border_and_align(cell)

    expenses = list(get_collection("expenses").find({"user_id": user_id}))
    for row_idx, expense in enumerate(expenses, 2):
        eid = str(expense["_id"])
        expected = float(expense.get("expected_amount", 0))
        ws2.cell(row=row_idx, column=1, value=expense.get("expense_name", "")).border = THIN_BORDER
        ws2.cell(row=row_idx, column=2, value=expected).border = THIN_BORDER
        for col_idx, month in enumerate(months, 3):
            payments = list(get_collection("expense_payments").find({
                "expense_id": eid, "user_id": user_id, "month_key": month["key"]
            }))
            received = calculate_totals(payments)
            status = get_cell_status(received, expected)
            cell = ws2.cell(row=row_idx, column=col_idx, value=received)
            cell.fill = STATUS_FILLS[status]
            cell.font = Font(color="FFFFFF", bold=True)
            _apply_border_and_align(cell)

    for col in range(1, len(headers2) + 1):
        ws2.column_dimensions[get_column_letter(col)].width = 22

    wb.save(filepath)
