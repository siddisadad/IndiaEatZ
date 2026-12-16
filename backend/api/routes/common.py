from functools import wraps

from flask import Blueprint, current_app, g, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.exceptions import Forbidden

from .. import auth_service

api = Blueprint("api", __name__, url_prefix="/api")
limiter = Limiter(get_remote_address)


@api.before_request
def csrf():
    is_write_request = request.method not in ("GET", "HEAD")
    if is_write_request and request.headers.get("X-IndiaEatZ") != "1":
        raise Forbidden()


def require_authentication(permission=None):
    """Check the access cookie before running a route and save its session."""
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            g.session = auth_service.authenticate_user(
                request.cookies.get("access"),
                current_app.config["JWT_SECRET"],
                permission,
            )
            return view(*args, **kwargs)

        return wrapped_view

    return decorator