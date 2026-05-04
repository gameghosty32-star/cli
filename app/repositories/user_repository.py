from app.repositories.base_repository import BaseRepository
from app.models.user import User
from typing import Optional, List


class UserRepository(BaseRepository):
    def __init__(self):
        super().__init__(User)

    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email address."""
        return self.session.query(User).filter_by(email=email).first()

    def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        return self.session.query(User).filter_by(id=user_id).first()

    def email_exists(self, email: str) -> bool:
        """Check if email already exists."""
        return self.session.query(User).filter_by(email=email).count() > 0

    def create_user(self, name: str, email: str, password_hash: str, role: str = 'customer') -> User:
        """Create a new user."""
        user = User(
            name=name,
            email=email,
            password_hash=password_hash,
            role=role
        )
        self.add(user)
        return user

    def update_last_login(self, user_id: int) -> bool:
        """Update user's last login timestamp."""
        from datetime import datetime
        user = self.get_by_id(user_id)
        if user:
            user.last_login = datetime.utcnow()
            self.commit()
            return True
        return False

    def get_all_users(self) -> List[User]:
        """Get all users."""
        return self.session.query(User).all()

    def get_users_by_role(self, role: str) -> List[User]:
        """Get users by role."""
        return self.session.query(User).filter_by(role=role).all()
