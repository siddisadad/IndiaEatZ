from flask import g, jsonify, request
from werkzeug.exceptions import Forbidden

from .common import api, require_authentication
from .. import auth_service, user_service


@api.get("/users")
@require_authentication("manage_users")
def list_users():
    page = request.args.get("page", 1, type=int)
    return jsonify(data=user_service.list_users(page))


@api.patch("/users/<int:uid>")
@require_authentication("manage_users")
def update_user(uid):
    body = request.json
    if isinstance(body, dict) and "approved" in body:
        can_approve_sellers = (
            "approve_sellers" in auth_service.get_user_permissions(g.session.user)
        )
        if not can_approve_sellers:
            raise Forbidden()
    return jsonify(data=user_service.update_user_account(uid, body))