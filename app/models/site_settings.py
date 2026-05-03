import json
from datetime import datetime

from app.db import db

_SITE_SETTINGS_CACHE = {}


class SiteSettings(db.Model):
    __tablename__ = "site_settings"

    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), nullable=False)
    value = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(50), nullable=False, default="string")
    locale = db.Column(db.String(10), nullable=False, default="pt_AO")
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint("key", "locale", name="uq_site_settings_key_locale"),
    )

    def __repr__(self):
        return f"<SiteSettings {self.key}:{self.locale}>"

    @staticmethod
    def _normalize_cache_key(key: str, locale: str) -> str:
        return f"{key}:{locale}"

    @staticmethod
    def get_setting(key: str, locale: str = "pt_AO"):
        cache_key = SiteSettings._normalize_cache_key(key, locale)
        if cache_key in _SITE_SETTINGS_CACHE:
            return _SITE_SETTINGS_CACHE[cache_key]

        setting = SiteSettings.query.filter_by(key=key, locale=locale).first()
        if not setting:
            return None

        if setting.type == "json":
            result = json.loads(setting.value)
        else:
            result = setting.value

        _SITE_SETTINGS_CACHE[cache_key] = result
        return result

    @staticmethod
    def clear_cache(key: str = None, locale: str = "pt_AO"):
        if key is None:
            _SITE_SETTINGS_CACHE.clear()
            return
        cache_key = SiteSettings._normalize_cache_key(key, locale)
        _SITE_SETTINGS_CACHE.pop(cache_key, None)
