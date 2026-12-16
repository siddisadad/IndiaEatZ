import logging
import os
import secrets

import pytest
from dotenv import load_dotenv
from werkzeug.exceptions import BadRequest

from backend.api import auth_service, create_app, db, login_repository, repository
from backend.api.models import Session, User

HEAD = {"X-IndiaEatZ": "1"}
PASSWORD = "a test password only"


@pytest.fixture
def app():
    if os.getenv("TEST_MYSQL"):
        load_dotenv()
        app = create_app()
    else:
        app = create_app(
            dict(
                SQLALCHEMY_DATABASE_URI="sqlite://",
                JWT_SECRET="a" * 40,
                RATELIMIT_STORAGE_URI="memory://",
            )
        )
    app.testing = True
    app.suffix = secrets.token_hex(12) + "@example.com"
    with app.app_context():
        repository.initialize_database()
    yield app
    with app.app_context():
        ids = db.select(User.id).where(User.email.endswith(app.suffix))
        db.session.execute(db.delete(Session).where(Session.user_id.in_(ids)))
        db.session.execute(db.delete(User).where(User.email.endswith(app.suffix)))
        db.session.commit()


def account(app, role):
    return dict(email=role + app.suffix, name="Test", role=role, password=PASSWORD)


def sign_in(client, data):
    return client.post(
        "/api/login",
        headers=HEAD,
        json={key: data[key] for key in ["email", "password"]},
    )


def test_validation():
    assert auth_service.normalize_email(" Test@Example.com ") == "test@example.com"
    with pytest.raises(BadRequest):
        auth_service.normalize_email("bad")
    with pytest.raises(BadRequest):
        auth_service.validate_fields([], ["name"])


def test_registration(app):
    c = app.test_client()

    def register(data):
        return c.post("/api/register", json=data, headers=HEAD)

    data = account(app, "customer")
    assert c.post("/api/register", json=data).status_code == 403
    assert register(account(app, "admin")).status_code == 400
    assert register(dict(data, password="short")).status_code == 400
    assert register(data).status_code == 201
    assert register(dict(data, email=data["email"].upper())).status_code == 409
    with app.app_context():
        assert login_repository.find_user_by_email(data["email"]).password_hash != PASSWORD


def test_login_route(app):
    client = app.test_client()
    data = account(app, "customer")
    client.post("/api/register", json=data, headers=HEAD)

    failed_login = sign_in(client, dict(data, password="wrong"))
    assert failed_login.status_code == 401
    assert failed_login.headers.get("Set-Cookie") is None
    assert client.get_cookie("access", path="/api") is None

    response = sign_in(client, data)
    assert response.status_code == 200
    assert response.json["data"]["email"] == data["email"]

    cookie = client.get_cookie("access", path="/api")
    assert cookie is not None
    assert cookie.http_only
    assert cookie.secure
    assert cookie.same_site == "Strict"
    assert cookie.path == "/api"
    assert client.get("/api/dashboard/customer").json["data"] == ["browse", "order"]
    assert client.get("/api/dashboard/admin").status_code == 403

    assert client.post("/api/logout", headers=HEAD).status_code == 200
    client.set_cookie("access", cookie.value, path="/api")
    assert client.get("/api/me").status_code == 401


def test_login_hides_whether_account_exists(app):
    client = app.test_client()
    data = account(app, "customer")
    client.post("/api/register", json=data, headers=HEAD)

    wrong_password = sign_in(client, dict(data, password="wrong"))
    unknown_account = sign_in(
        client,
        dict(data, email="missing" + app.suffix),
    )

    assert wrong_password.status_code == 401
    assert unknown_account.status_code == 401
    assert wrong_password.json == unknown_account.json
    assert client.get_cookie("access", path="/api") is None


def test_login_logs_progress_without_credentials(app, caplog):
    caplog.set_level(logging.DEBUG)
    client = app.test_client()
    data = account(app, "customer")
    client.post("/api/register", json=data, headers=HEAD)

    response = sign_in(client, data)
    messages = " ".join(record.getMessage() for record in caplog.records)

    assert response.status_code == 200
    assert "Login request received." in messages
    assert "Login succeeded." in messages
    assert data["email"] not in messages
    assert data["password"] not in messages
    assert client.get_cookie("access", path="/api").value not in messages


def test_registration_logs_progress_without_personal_data(app, caplog):
    caplog.set_level(logging.DEBUG)
    client = app.test_client()
    data = account(app, "customer")

    response = client.post("/api/register", json=data, headers=HEAD)
    messages = " ".join(record.getMessage() for record in caplog.records)

    assert response.status_code == 201
    assert "Registration request received." in messages
    assert "Registration succeeded." in messages
    assert data["name"] not in messages
    assert data["email"] not in messages
    assert data["password"] not in messages


def test_seller(app):
    c, admin = app.test_client(), app.test_client()
    seller = account(app, "seller")
    uid = c.post("/api/register", json=seller, headers=HEAD).json["data"]["id"]
    assert sign_in(c, seller).status_code == 200
    path = f"/api/users/{uid}"
    assert c.get("/api/dashboard/seller").status_code == 403
    assert c.patch(path, json={"approved": True}, headers=HEAD).status_code == 403
    data = account(app, "admin")
    with app.app_context():
        auth_service.register_user(data, bootstrap=True)
    assert sign_in(admin, data).status_code == 200
    assert admin.get("/api/users").status_code == 200
    assert admin.patch(path, json={"approved": True}, headers=HEAD).status_code == 200
    assert c.get("/api/dashboard/seller").status_code == 200
    assert admin.patch(path, json={"active": False}, headers=HEAD).status_code == 200
    assert c.get("/api/me").status_code == 401
    assert sign_in(c, seller).status_code == 401
