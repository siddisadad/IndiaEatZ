import secrets
import time

import jwt
from email_validator import validate_email, EmailNotValidError
from werkzeug.exceptions import BadRequest, Conflict, Forbidden, Unauthorized, NotFound
from werkzeug.security import check_password_hash, generate_password_hash

from . import repository as repo
from .models import Session

DUMMY = generate_password_hash(secrets.token_hex(32))
TTL = 3600


def fields(body, required):
    if not isinstance(body, dict) or set(body) != set(required):
        raise BadRequest("Invalid request fields.")
    if any(not isinstance(v, str) or not v.strip() for v in body.values()):
        raise BadRequest("Complete all fields.")


def email_key(raw):
    try:
        return validate_email(raw.strip(), check_deliverability=False,
                              allow_smtputf8=False).ascii_email.lower()
    except EmailNotValidError:
        raise BadRequest("Enter a valid email address.")


def register(body, *, bootstrap=False):
    fields(body, ["name", "email", "password", "role"])
    role = body["role"]
    if role not in (["admin"] if bootstrap else ["customer", "seller"]):
        raise BadRequest("Invalid account type.")
    name = body["name"].strip()
    if len(name) > 80 or not 12 <= len(body["password"]) <= 128:
        raise BadRequest("Use a name up to 80 characters and a password of 12–128 characters.")
    user = repo.insert_user(name=name, email=email_key(body["email"]), role_name=role,
                            approved=role != "seller", password_hash=generate_password_hash(body["password"]))
    if not user:
        raise Conflict("Account could not be created. Try signing in.")
    return profile(user)


def profile(user):
    return dict(id=user.id, name=user.name, email=user.email, role=user.role_name,
                approved=user.approved, active=user.active)


def login(body, secret):
    fields(body, ["email", "password"])
    user = repo.by_email(email_key(body["email"]))
    valid = check_password_hash(user.password_hash if user else DUMMY, body["password"])
    if not valid or not user or not user.active:
        raise Unauthorized("Incorrect email or password.")
    user = repo.lock_user(user.id)
    if not user.active:
        raise Unauthorized()
    key = secrets.token_hex(32)
    expires = int(time.time()) + TTL
    repo.save(Session(id=key, user_id=user.id, expires=expires))
    token = jwt.encode(dict(sub=str(user.id), jti=key, exp=expires), secret, algorithm="HS256")
    return profile(user), token


def authenticate(token, secret, permission=None):
    try:
        claims = jwt.decode(token or "", secret, algorithms=["HS256"],
                            options={"require": ["sub", "exp", "jti"]})
    except jwt.InvalidTokenError:
        raise Unauthorized("Please sign in.")
    session = repo.get_session(claims["jti"])
    if not session or session.expires <= time.time() or str(session.user_id) != claims["sub"] or not session.user.active:
        raise Unauthorized("Please sign in.")
    if permission and permission not in capabilities(session.user):
        raise Forbidden()
    return session


def capabilities(user):
    return sorted(p.name for p in user.role.permissions) if user.approved and user.active else []


def change(uid, body):
    user = repo.lock_user(uid)
    if not user:
        raise NotFound()
    if user.role_name == "admin":
        raise Forbidden()
    if isinstance(body, dict) and set(body) == {"active"} and type(body["active"]) is bool:
        user.active = body["active"]
    elif user.role_name == "seller" and body == {"approved": True} and body["approved"] is True:
        user.approved = True
    else:
        raise BadRequest("Invalid account change.")
    repo.update_user(user)
    return profile(user)


def logout(session):
    repo.remove_session(session)


def list_users(page):
    if not page or not 1 <= page <= 1000000:
        raise BadRequest("Invalid page.")
    return [profile(user) for user in repo.users(page)]
