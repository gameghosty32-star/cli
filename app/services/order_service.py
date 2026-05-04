from typing import Optional


class OrderService:
    def __init__(self, db_session):
        self.db = db_session

    def reserve_stock(self, product_id: int, quantity: int) -> bool:
        """Atomically reserve stock for a product"""
        # Use raw SQL for atomic update
        result = self.db.execute(
            """
            UPDATE products
            SET stock = stock - :quantity
            WHERE id = :product_id AND stock >= :quantity
            """,
            {'product_id': product_id, 'quantity': quantity}
        )

        # Check if update affected any rows
        return result.rowcount > 0

    def check_stock_availability(self, product_id: int, quantity: int) -> bool:
        """Check if product has sufficient stock"""
        result = self.db.execute(
            "SELECT stock FROM products WHERE id = :product_id",
            {'product_id': product_id}
        ).fetchone()

        if not result:
            return False

        return result[0] >= quantity

    def calculate_order_total(self, items: list) -> float:
        """Calculate total price for order items"""
        if not items:
            return 0.0

        # Build query to get prices
        product_ids = [item['product_id'] for item in items]
        placeholders = ','.join([':id' + str(i) for i in range(len(product_ids))])
        params = {f'id{i}': pid for i, pid in enumerate(product_ids)}

        result = self.db.execute(
            f"SELECT id, price FROM products WHERE id IN ({placeholders})",
            params
        ).fetchall()

        price_map = {row[0]: row[1] for row in result}

        total = 0.0
        for item in items:
            price = price_map.get(item['product_id'], 0)
            total += price * item['quantity']

        return total

    def validate_order_items(self, items: list) -> dict:
        """Validate order items and return validation result"""
        errors = []
        valid_items = []

        for item in items:
            product_id = item.get('product_id')
            quantity = item.get('quantity', 0)

            if not product_id or quantity <= 0:
                errors.append(f"Invalid item: {item}")
                continue

            if not self.check_stock_availability(product_id, quantity):
                errors.append(f"Insufficient stock for product {product_id}")
                continue

            valid_items.append(item)

        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'valid_items': valid_items
        }
