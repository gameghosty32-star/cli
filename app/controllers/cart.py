from flask import Blueprint, current_app, jsonify

cart_bp = Blueprint("cart", __name__)


@cart_bp.route("/")
def cart_home():
    labels = current_app.config["LOCALE_LABELS"]
    return jsonify({"message": labels.get("cart_label", "Carrinho")})
