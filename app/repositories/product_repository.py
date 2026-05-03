from typing import List, Optional

from app.db import db
from app.models.product import Product
from app.repositories.base_repository import BaseRepository


class ProductRepository(BaseRepository):
    def __init__(self, session=None):
        super().__init__(Product, session)

    def get_by_seller(self, seller_id: int, page: int = 1, per_page: int = 20) -> List[Product]:
        offset = (page - 1) * per_page
        return self.session.query(Product).filter_by(seller_id=seller_id).offset(offset).limit(per_page).all()

    def get_active_products(self, page: int = 1, per_page: int = 20) -> List[Product]:
        offset = (page - 1) * per_page
        return self.session.query(Product).filter_by(status='active').offset(offset).limit(per_page).all()

    def get_by_category(self, category: str, page: int = 1, per_page: int = 20) -> List[Product]:
        offset = (page - 1) * per_page
        return self.session.query(Product).filter_by(category=category).offset(offset).limit(per_page).all()

    def update_stock(self, product_id: int, new_stock: int) -> Optional[Product]:
        product = self.get_by_id(product_id)
        if product:
            product.stock = new_stock
            self.commit()
        return product
