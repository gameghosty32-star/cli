from datetime import datetime

from app.db import db


class CMSContent(db.Model):
    __tablename__ = "cms_content"

    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), nullable=False)
    value = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(20), nullable=False, default="str")  # str, int, bool, json, image
    locale = db.Column(db.String(10), nullable=False, default="pt_AO")
    updated_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint("key", "locale", name="uq_cms_content_key_locale"),
        db.Index("ix_cms_content_key_locale", "key", "locale"),
    )

    # Relationships
    updated_by_user = db.relationship("User", back_populates="cms_updates")

    def __repr__(self):
        return f"<CMSContent {self.key}:{self.locale}>"

    def get_parsed_value(self):
        if self.type == "int":
            return int(self.value)
        elif self.type == "bool":
            return self.value.lower() in ("true", "1", "yes")
        elif self.type == "json":
            import json
            return json.loads(self.value)
        else:
            return self.value

    def set_value(self, value):
        if self.type == "int":
            self.value = str(int(value))
        elif self.type == "bool":
            self.value = "true" if value else "false"
        elif self.type == "json":
            import json
            self.value = json.dumps(value)
        else:
            self.value = str(value)
