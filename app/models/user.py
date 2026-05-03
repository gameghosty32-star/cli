from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

from app.db import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="buyer")  # admin, seller, buyer
    is_verified = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    products = db.relationship("Product", back_populates="seller", lazy="dynamic")
    cart_items = db.relationship("CartItem", back_populates="user", lazy="dynamic")
    orders_as_buyer = db.relationship("Order", back_populates="buyer", foreign_keys="Order.buyer_id", lazy="dynamic")
    orders_as_seller = db.relationship("Order", back_populates="seller", foreign_keys="Order.seller_id", lazy="dynamic")
    cms_updates = db.relationship("CMSContent", back_populates="updated_by_user", lazy="dynamic")

    def __repr__(self):
        return f"<User {self.email}>"

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
