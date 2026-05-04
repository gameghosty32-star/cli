from typing import Optional


class CMSService:
    def __init__(self, cms_repo):
        self.cms_repo = cms_repo

    def get_label(self, key: str, locale: str = 'pt_AO') -> Optional[str]:
        """Get label with fallback to pt_AO"""
        return self.cms_repo.get_label(key, locale)

    def update_label(self, key: str, locale: str, value: str, updated_by: int) -> bool:
        """Update label if user has admin permissions"""
        # Validate that updated_by is admin (this would be checked by caller)
        # For now, assume validation is done at controller level
        result = self.cms_repo.update_label(key, locale, value, updated_by)
        return result is not None

    def create_label(self, key: str, value: str, updated_by: int, locale: str = 'pt_AO', content_type: str = 'str') -> bool:
        """Create new label if user has admin permissions"""
        # Validation done at controller level
        try:
            self.cms_repo.create_label(key, value, locale, content_type, updated_by)
            return True
        except Exception:
            return False

    def get_all_labels(self, locale: str = 'pt_AO') -> dict:
        """Get all labels for a locale"""
        return self.cms_repo.get_all_labels(locale)

    def bulk_update_labels(self, updates: dict, updated_by: int, locale: str = 'pt_AO') -> int:
        """Bulk update labels"""
        return self.cms_repo.bulk_update_labels(updates, locale, updated_by)
