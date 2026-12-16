from werkzeug.exceptions import BadRequest, Forbidden, NotFound

from . import repository
from .auth_service import get_user_profile


def update_user_account(user_id, body):
    user = repository.get_user_for_update(user_id)
    if not user:
        raise NotFound()
    if user.role_name == "admin":
        raise Forbidden()
    if (
        isinstance(body, dict)
        and set(body) == {"active"}
        and type(body["active"]) is bool
    ):
        user.active = body["active"]
    elif (
        user.role_name == "seller"
        and body == {"approved": True}
        and body["approved"] is True
    ):
        user.approved = True
    else:
        raise BadRequest("Invalid account change.")
    repository.save_user_changes(user)
    return get_user_profile(user)


def list_users(page):
    if not page or not 1 <= page <= 1_000_000:
        raise BadRequest("Invalid page.")
    return [get_user_profile(user) for user in repository.list_users(page)]