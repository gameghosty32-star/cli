from datetime import datetime

from app.db import db


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    buyer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    total_kwanza = db.Column(db.Float, nullable=False)
    whatsapp_payload = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default="pending")  # pending, paid, shipped, delivered, cancelled
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    buyer = db.relationship("User", back_populates="orders_as_buyer", foreign_keys=[buyer_id])
    seller = db.relationship("User", back_populates="orders_as_seller", foreign_keys=[seller_id])

    def __repr__(self):
        return f"<Order {self.id} buyer={self.buyer_id} seller={self.seller_id} status={self.status}>"
