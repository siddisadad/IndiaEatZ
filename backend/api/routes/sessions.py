from flask import g, jsonify
from werkzeug.exceptions import Forbidden

from .common import api, require_authentication
from .. import auth_service


@api.post("/logout")
@require_authentication()
def logout():
    auth_service.logout_user(g.session)
    response = jsonify(data=None)
    response.delete_cookie("access", path="/api")
    return response


@api.get("/me")
@require_authentication()
def me():
    return jsonify(data=auth_service.get_user_profile(g.session.user))


@api.get("/dashboard/<role>")
@require_authentication()
def dashboard(role):
    user = g.session.user
    if role != user.role_name or not user.approved:
        raise Forbidden()
    return jsonify(data=auth_service.get_user_permissions(user))
