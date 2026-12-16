from flask import current_app, jsonify, request

from .common import api, limiter
from .. import auth_service


@api.post("/login")
@limiter.limit("10/minute")
def login():
    current_app.logger.info("Login request received.")
    user, token = auth_service.login_user(
        request.json,
        current_app.config["JWT_SECRET"],
    )
    response = jsonify(data=user)
    response.set_cookie(
        "access",
        token,
        max_age=auth_service.SESSION_TTL_SECONDS,
        httponly=True,
        secure=current_app.config["COOKIE_SECURE"],
        samesite="Strict",
        path="/api",
    )
    current_app.logger.debug("Session cookie was added to the login response.")
    return response
