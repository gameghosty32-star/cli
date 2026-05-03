from datetime import datetime

from app.db import db


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    seller_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)
    image_url = db.Column(db.String(500), nullable=True)
    category = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(20), nullable=False, default="draft")  # draft, active
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    seller = db.relationship("User", back_populates="products")
    cart_items = db.relationship("CartItem", back_populates="product", lazy="dynamic")

    def __repr__(self):
        return f"<Product {self.name}>"
