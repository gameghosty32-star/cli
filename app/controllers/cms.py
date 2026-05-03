from flask import Blueprint, current_app, jsonify

cms_bp = Blueprint("cms", __name__)


@cms_bp.route("/")
def cms_home():
    labels = current_app.config["LOCALE_LABELS"]
    return jsonify({"message": labels.get("cms_label", "CMS")})
