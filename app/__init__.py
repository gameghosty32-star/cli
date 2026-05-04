import json
from pathlib import Path

from flask import Flask
from flask_jwt_extended import JWTManager
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from app.config import Config
from app.controllers.auth import auth_bp
from app.controllers.admin import admin_bp
from app.controllers.cart import cart_bp
from app.controllers.cms import cms_bp
from app.controllers.public import public_bp
from app.db import db
from app.middleware import register_middleware


jwt = JWTManager()
csrf = CSRFProtect()
login_manager = LoginManager()


@login_manager.user_loader
def load_user(user_id):
    return None


def load_locale_labels():
    locale_path = Path(__file__).resolve().parent / "locale" / "pt_AO.json"
    with locale_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def register_blueprints(app):
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(public_bp)
    app.register_blueprint(cart_bp, url_prefix="/cart")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(cms_bp, url_prefix="/cms")


from app.repositories import CMSRepository
from app.services import CMSService

# ... existing code ...

def create_app(config_class=None):
    config_class = config_class or Config
    app = Flask(__name__, template_folder="views")
    app.config.from_object(config_class)
    if hasattr(config_class, "validate"):
        config_class.validate()
    app.config["BABEL_DEFAULT_LOCALE"] = "pt_AO"
    app.config["LOCALE_LABELS"] = load_locale_labels()

    db.init_app(app)
    jwt.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    register_middleware(app)
    register_blueprints(app)

    # Add template functions with fallback CMS service
    @app.context_processor
    def inject_template_vars():
        class FallbackCMSService:
            def get_label(self, key: str, locale: str = 'pt_AO') -> str:
                # Return key as fallback with basic formatting
                return key.replace('_', ' ').title()
        cms_service = FallbackCMSService()
        return {
            'cms_label': cms_service.get_label
        }

    return app
