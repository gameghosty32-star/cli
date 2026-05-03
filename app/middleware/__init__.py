from app.middleware.request_logging import register_request_middleware

__all__ = ["register_middleware"]


def register_middleware(app):
    register_request_middleware(app)
