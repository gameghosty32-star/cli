from flask import Blueprint, current_app, jsonify

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/")
def admin_home():
    labels = current_app.config["LOCALE_LABELS"]
    return jsonify({"message": labels.get("admin_label", "Administração")})
