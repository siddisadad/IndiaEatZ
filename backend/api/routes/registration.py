from flask import current_app, jsonify, request

from .common import api, limiter
from .. import auth_service


@api.post("/register")
@limiter.limit("10/minute")
def register():
    current_app.logger.info("Registration request received.")
    user = auth_service.register_user(request.json)
    response = jsonify(data=user)
    current_app.logger.debug("Registration response was prepared.")
    return response, 201
