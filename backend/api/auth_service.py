import secrets
import time

import jwt
from email_validator import EmailNotValidError, validate_email
from flask import current_app
from werkzeug.exceptions import BadRequest, Conflict, Forbidden, Unauthorized
from werkzeug.security import check_password_hash, generate_password_hash

from . import login_repository, registration_repository, repository
from .models import Session

# Check a password hash even when the email is not registered.
DUMMY_PASSWORD_HASH = generate_password_hash(secrets.token_hex(32))
SESSION_TTL_SECONDS = 3600


def validate_fields(body, required):
    if not isinstance(body, dict) or set(body) != set(required):
        raise BadRequest("Invalid request fields.")
    if any(not isinstance(v, str) or not v.strip() for v in body.values()):
        raise BadRequest("Complete all fields.")


def normalize_email(raw):
    try:
        return validate_email(
            raw.strip(),
            check_deliverability=False,
            allow_smtputf8=False,
        ).ascii_email.lower()
    except EmailNotValidError:
        raise BadRequest("Enter a valid email address.")


def register_user(body, *, bootstrap=False):
    logger = current_app.logger
    logger.debug("Checking registration request fields.")
    try:
        validate_fields(body, ["name", "email", "password", "role"])
    except BadRequest:
        logger.warning("Registration rejected because the request fields are invalid.")
        raise
    logger.debug("Registration request fields are valid.")

    role = body["role"]
    allowed_roles = ["admin"] if bootstrap else ["customer", "seller"]
    if role not in allowed_roles:
        logger.warning("Registration rejected because the account type is invalid.")
        raise BadRequest("Invalid account type.")

    logger.debug("Checking the name and password lengths.")
    name = body["name"].strip()
    password = body["password"]
    if len(name) > 80 or len(password) < 12 or len(password) > 128:
        logger.warning("Registration rejected because the name or password length is invalid.")
        raise BadRequest("Use a name up to 80 characters and a password of 12–128 characters.")
    logger.debug("Name and password lengths are valid.")

    logger.debug("Checking the email address.")
    try:
        email = normalize_email(body["email"])
    except BadRequest:
        logger.warning("Registration rejected because the email address is invalid.")
        raise
    logger.debug("Email address is valid.")

    logger.debug("Creating a password hash.")
    password_hash = generate_password_hash(password)
    logger.debug("Password hash created.")

    logger.debug("Saving the new account.")
    user = registration_repository.create_user(
        name=name,
        email=email,
        role_name=role,
        approved=role != "seller",
        password_hash=password_hash,
    )
    if not user:
        logger.warning("Registration rejected because the account could not be created.")
        raise Conflict("Account could not be created. Try signing in.")
    logger.info("Registration succeeded.")
    return get_user_profile(user)


def get_user_profile(user):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role_name,
        "approved": user.approved,
        "active": user.active,
    }


def login_user(body, secret):
    logger = current_app.logger
    logger.debug("Checking login request fields.")
    try:
        validate_fields(body, ["email", "password"])
    except BadRequest:
        logger.warning("Login rejected because the request fields are invalid.")
        raise
    logger.debug("Login request fields are valid.")

    logger.debug("Checking the email address.")
    try:
        email = normalize_email(body["email"])
    except BadRequest:
        logger.warning("Login rejected because the email address is invalid.")
        raise
    logger.debug("Email address is valid.")

    logger.debug("Looking up the account.")
    user = login_repository.find_user_by_email(email)
    logger.debug("Account lookup finished.")

    password_hash = user.password_hash if user else DUMMY_PASSWORD_HASH
    password_matches = check_password_hash(password_hash, body["password"])
    if not password_matches or not user or not user.active:
        logger.warning("Login rejected because the credentials are invalid.")
        raise Unauthorized("Incorrect email or password.")

    logger.debug("Credentials are valid; checking account status.")
    user = repository.get_user_for_update(user.id)
    if not user or not user.active:
        logger.warning("Login rejected because the account is unavailable.")
        raise Unauthorized()
    logger.debug("Account is active.")

    key = secrets.token_hex(32)
    expires = int(time.time()) + SESSION_TTL_SECONDS
    session = Session(id=key, user_id=user.id, expires=expires)
    login_repository.save_session(session)
    logger.debug("Login session was saved.")

    token = jwt.encode(
        {"sub": str(user.id), "jti": key, "exp": expires},
        secret,
        algorithm="HS256",
    )
    logger.debug("Access token was created.")
    logger.info("Login succeeded.")
    return get_user_profile(user), token


def authenticate_user(token, secret, permission=None):
    try:
        claims = jwt.decode(
            token or "",
            secret,
            algorithms=["HS256"],
            options={"require": ["sub", "exp", "jti"]},
        )
    except jwt.InvalidTokenError:
        raise Unauthorized("Please sign in.")
    session = login_repository.find_session(claims["jti"])
    if (
        not session
        or session.expires <= time.time()
        or str(session.user_id) != claims["sub"]
        or not session.user.active
    ):
        raise Unauthorized("Please sign in.")
    if permission and permission not in get_user_permissions(session.user):
        raise Forbidden()
    return session


def get_user_permissions(user):
    if not user.approved or not user.active:
        return []
    return sorted(permission.name for permission in user.role.permissions)


def logout_user(session):
    login_repository.delete_session(session)
