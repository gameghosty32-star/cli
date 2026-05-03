from flask import Blueprint, current_app, render_template

public_bp = Blueprint("public", __name__)


@public_bp.route("/")
def home():
    labels = current_app.config["LOCALE_LABELS"]
    return render_template("public/index.html", labels=labels)
