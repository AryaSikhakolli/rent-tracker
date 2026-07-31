import os
from flask import Blueprint, send_file, jsonify
from utils.excel_export import export_credit, export_debit, export_complete
from utils.auth_utils import login_required, current_user_id
from datetime import datetime

export_bp = Blueprint("export", __name__, url_prefix="/api/export")

EXPORT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)


@export_bp.route("/credit", methods=["GET"])
@login_required
def export_credit_route():
    uid = current_user_id()
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(EXPORT_DIR, f"credit_{uid}_{ts}.xlsx")
    export_credit(filepath, uid)
    return send_file(filepath, as_attachment=True,
                     download_name=f"credit_{ts}.xlsx",
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


@export_bp.route("/debit", methods=["GET"])
@login_required
def export_debit_route():
    uid = current_user_id()
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(EXPORT_DIR, f"debit_{uid}_{ts}.xlsx")
    export_debit(filepath, uid)
    return send_file(filepath, as_attachment=True,
                     download_name=f"debit_{ts}.xlsx",
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


@export_bp.route("/complete", methods=["GET"])
@login_required
def export_complete_route():
    uid = current_user_id()
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(EXPORT_DIR, f"complete_report_{uid}_{ts}.xlsx")
    export_complete(filepath, uid)
    return send_file(filepath, as_attachment=True,
                     download_name=f"complete_report_{ts}.xlsx",
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
