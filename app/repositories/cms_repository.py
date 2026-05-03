import json
from functools import lru_cache
from typing import Optional

from app.db import db
from app.models.cms_content import CMSContent
from app.repositories.base_repository import BaseRepository


class CMSRepository(BaseRepository):
    def __init__(self, session=None):
        super().__init__(CMSContent, session)

    @lru_cache(maxsize=128)
    def get_label(self, key: str, locale: str = 'pt_AO') -> Optional[str]:
        """Get label with fallback: specific locale -> pt_AO -> None"""
        # Try specific locale first
        content = self.get_first_by_filter(key=key, locale=locale)
        if content:
            return content.get_parsed_value()

        # Fallback to pt_AO if not already trying it
        if locale != 'pt_AO':
            content = self.get_first_by_filter(key=key, locale='pt_AO')
            if content:
                return content.get_parsed_value()

        return None

    def update_label(self, key: str, locale: str, new_value: str, updated_by: Optional[int] = None) -> Optional[CMSContent]:
        """Update label value, validating key exists"""
        content = self.get_first_by_filter(key=key, locale=locale)
        if not content:
            return None  # Key must exist for update

        content.set_value(new_value)
        if updated_by:
            content.updated_by = updated_by

        self.commit()
        # Invalidate cache
        self._clear_cache()
        return content

    def create_label(self, key: str, value: str, locale: str = 'pt_AO', content_type: str = 'str', updated_by: Optional[int] = None) -> CMSContent:
        """Create new label"""
        content = CMSContent(
            key=key,
            value=value,
            type=content_type,
            locale=locale,
            updated_by=updated_by
        )
        self.add(content)
        self.commit()
        # Invalidate cache
        self._clear_cache()
        return content

    def get_all_labels(self, locale: str = 'pt_AO') -> dict:
        """Get all labels for a locale as dict"""
        contents = self.get_by_filter(locale=locale)
        return {content.key: content.get_parsed_value() for content in contents}

    def bulk_update_labels(self, updates: dict, locale: str = 'pt_AO', updated_by: Optional[int] = None) -> int:
        """Bulk update multiple labels. Returns count of updated items."""
        updated_count = 0
        for key, value in updates.items():
            if self.update_label(key, locale, value, updated_by):
                updated_count += 1
        return updated_count

    def _clear_cache(self):
        """Clear the lru_cache for get_label"""
        self.get_label.cache_clear()
