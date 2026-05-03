from flask import Blueprint, current_app, jsonify

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/")
def auth_status():
    labels = current_app.config["LOCALE_LABELS"]
    return jsonify({"message": labels.get("auth_greeting", "Autenticação")})
