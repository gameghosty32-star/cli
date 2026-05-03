from flask import current_app, request


def register_request_middleware(app):
    @app.before_request
    def log_request_info():
        current_app.logger.debug("Request path: %s", request.path)
