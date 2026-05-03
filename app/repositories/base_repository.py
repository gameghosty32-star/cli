from typing import List, Optional, Type, TypeVar

from app.db import db

T = TypeVar('T')


class BaseRepository:
    def __init__(self, model: Type[T], session=None):
        self.model = model
        self.session = session or db.session

    def get_by_id(self, id: int) -> Optional[T]:
        return self.session.query(self.model).get(id)

    def get_all(self, page: int = 1, per_page: int = 20) -> List[T]:
        offset = (page - 1) * per_page
        return self.session.query(self.model).offset(offset).limit(per_page).all()

    def add(self, entity: T) -> T:
        self.session.add(entity)
        return entity

    def update(self, entity: T) -> T:
        # Entity is already attached to session, just return it
        return entity

    def delete(self, entity: T) -> None:
        self.session.delete(entity)

    def commit(self) -> None:
        self.session.commit()

    def rollback(self) -> None:
        self.session.rollback()

    def get_by_filter(self, **filters) -> List[T]:
        query = self.session.query(self.model)
        for key, value in filters.items():
            query = query.filter(getattr(self.model, key) == value)
        return query.all()

    def get_first_by_filter(self, **filters) -> Optional[T]:
        query = self.session.query(self.model)
        for key, value in filters.items():
            query = query.filter(getattr(self.model, key) == value)
        return query.first()
