from functools import wraps
from flask import Blueprint, request, current_app, g, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.exceptions import Forbidden
from . import service

api = Blueprint("auth", __name__, url_prefix="/api")
limiter = Limiter(get_remote_address)


@api.before_request
def csrf():
    if request.method not in ("GET", "HEAD") and request.headers.get("X-IndiaEatZ") != "1":
        raise Forbidden()


def protected(permission=None):
    def decorate(fn):
        @wraps(fn)
        def handler(*args, **kwargs):
            g.session = service.authenticate(request.cookies.get("access"),
                                             current_app.config["JWT_SECRET"], permission)
            return fn(*args, **kwargs)
        return handler
    return decorate


@api.post("/register")
@limiter.limit("10/minute")
def register():
    return jsonify(data=service.register(request.json)), 201


@api.post("/login")
@limiter.limit("10/minute")
def login():
    user, token = service.login(request.json, current_app.config["JWT_SECRET"])
    response = jsonify(data=user)
    response.set_cookie("access", token, max_age=service.TTL, httponly=True,
                        secure=current_app.config["COOKIE_SECURE"], samesite="Strict", path="/api")
    return response


@api.post("/logout")
@protected()
def logout():
    service.logout(g.session)
    response = jsonify(data=None)
    response.delete_cookie("access", path="/api")
    return response


@api.get("/me")
@protected()
def me():
    return jsonify(data=service.profile(g.session.user))


@api.get("/dashboard/<role>")
@protected()
def dashboard(role):
    user = g.session.user
    if role != user.role_name or not user.approved:
        raise Forbidden()
    return jsonify(data=service.capabilities(user))


@api.get("/users")
@protected("manage_users")
def users():
    return jsonify(data=service.list_users(request.args.get("page", 1, type=int)))


@api.patch("/users/<int:uid>")
@protected("manage_users")
def update(uid):
    body = request.json
    if isinstance(body, dict) and "approved" in body and "approve_sellers" not in service.capabilities(g.session.user):
        raise Forbidden()
    return jsonify(data=service.change(uid, body))
