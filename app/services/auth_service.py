import datetime
from typing import Dict

import jwt


class AuthService:
    def __init__(self, jwt_secret: str, jwt_algorithm: str = "HS256"):
        self.jwt_secret = jwt_secret
        self.jwt_algorithm = jwt_algorithm

    def create_tokens(self, user) -> Dict[str, str]:
        """Create access and refresh tokens for user"""
        now = datetime.datetime.utcnow()

        # Access token (15 minutes)
        access_payload = {
            'user_id': user.id,
            'email': user.email,
            'role': user.role,
            'type': 'access',
            'iat': now,
            'exp': now + datetime.timedelta(minutes=15)
        }

        # Refresh token (7 days)
        refresh_payload = {
            'user_id': user.id,
            'type': 'refresh',
            'iat': now,
            'exp': now + datetime.timedelta(days=7)
        }

        access_token = jwt.encode(access_payload, self.jwt_secret, algorithm=self.jwt_algorithm)
        refresh_token = jwt.encode(refresh_payload, self.jwt_secret, algorithm=self.jwt_algorithm)

        return {
            'access_token': access_token,
            'refresh_token': refresh_token,
            'expires_in': 900  # 15 minutes in seconds
        }

    def verify_token(self, token: str, token_type: str = 'access') -> Dict:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=[self.jwt_algorithm])
            if payload.get('type') != token_type:
                raise jwt.InvalidTokenError("Invalid token type")
            return payload
        except jwt.ExpiredSignatureError:
            raise ValueError("Token has expired")
        except jwt.InvalidTokenError:
            raise ValueError("Invalid token")

    def refresh_access_token(self, refresh_token: str) -> Dict[str, str]:
        """Create new access token from valid refresh token"""
        payload = self.verify_token(refresh_token, 'refresh')

        # Create new access token
        now = datetime.datetime.utcnow()
        access_payload = {
            'user_id': payload['user_id'],
            'email': payload.get('email'),  # May not be in refresh token
            'role': payload.get('role'),    # May not be in refresh token
            'type': 'access',
            'iat': now,
            'exp': now + datetime.timedelta(minutes=15)
        }

        access_token = jwt.encode(access_payload, self.jwt_secret, algorithm=self.jwt_algorithm)

        return {
            'access_token': access_token,
            'expires_in': 900
        }
