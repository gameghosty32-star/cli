import os
from datetime import timedelta
from dotenv import load_dotenv

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _require_env_var(name: str) -> str:
    value = os.environ.get(name, "")
    if not value:
        raise RuntimeError(f"Environment variable {name} is required in production")
    return value


class BaseConfig:
    SECRET_KEY = os.environ.get("SECRET_KEY") or os.urandom(32)
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY") or SECRET_KEY
    SQLALCHEMY_DATABASE_URI = os.environ.get("DB_URI", "sqlite:///dev.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=15)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)
    BABEL_DEFAULT_LOCALE = "pt_AO"
    LOCALE = "pt_AO"


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    ENV = "development"
    SQLALCHEMY_DATABASE_URI = os.environ.get("DB_URI", "sqlite:///instance/dev.db")


class ProductionConfig(BaseConfig):
    DEBUG = False
    ENV = "production"
    SECRET_KEY = os.environ.get("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DB_URI")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", SECRET_KEY)

    @classmethod
    def validate(cls):
        if not cls.SECRET_KEY:
            raise RuntimeError("Environment variable SECRET_KEY is required in production")
        if not cls.SQLALCHEMY_DATABASE_URI:
            raise RuntimeError("Environment variable DB_URI is required in production")


Config = DevelopmentConfig
