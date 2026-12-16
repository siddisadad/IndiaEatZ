import os
import secrets
import pytest
from dotenv import load_dotenv
from werkzeug.exceptions import BadRequest
from api import create_app, repository, service, db
from api.models import Session, User

HEAD = {"X-IndiaEatZ":"1"}
PASSWORD = "a test password only"


@pytest.fixture
def app():
    if os.getenv("TEST_MYSQL"):
        load_dotenv()
        app = create_app()
    else:
        app = create_app(dict(SQLALCHEMY_DATABASE_URI="sqlite://", JWT_SECRET="a"*40,
                              RATELIMIT_STORAGE_URI="memory://"))
    app.testing = True
    app.suffix = secrets.token_hex(12)+"@example.com"
    with app.app_context():
        repository.initialize()
    yield app
    with app.app_context():
        ids = db.select(User.id).where(User.email.endswith(app.suffix))
        db.session.execute(db.delete(Session).where(Session.user_id.in_(ids)))
        db.session.execute(db.delete(User).where(User.email.endswith(app.suffix)))
        db.session.commit()


def account(app, role):
    return dict(email=role+app.suffix, name="Test", role=role, password=PASSWORD)


def sign_in(client, data):
    return client.post("/api/login", headers=HEAD,
                       json={k:data[k] for k in ["email","password"]})


def test_validation():
    assert service.email_key(" Test@Example.com ") == "test@example.com"
    with pytest.raises(BadRequest):
        service.email_key("bad")
    with pytest.raises(BadRequest):
        service.fields([], ["name"])


def test_registration(app):
    c = app.test_client()
    def register(data):
        return c.post("/api/register",json=data,headers=HEAD)
    data = account(app,"customer")
    assert c.post("/api/register",json=data).status_code == 403
    assert register(account(app,"admin")).status_code == 400
    assert register(dict(data,password="short")).status_code == 400
    assert register(data).status_code == 201
    assert register(dict(data,email=data["email"].upper())).status_code == 409
    assert sign_in(c,dict(data,password="wrong")).status_code == 401
    with app.app_context():
        assert repository.by_email(data["email"]).password_hash != PASSWORD
    assert sign_in(c,data).status_code == 200
    cookie = c.get_cookie("access",path="/api")
    assert cookie.http_only and cookie.same_site == "Strict"
    assert c.get("/api/dashboard/customer").json["data"] == ["browse","order"]
    assert c.get("/api/dashboard/admin").status_code == 403
    assert c.post("/api/logout",headers=HEAD).status_code == 200
    c.set_cookie("access",cookie.value,path="/api")
    assert c.get("/api/me").status_code == 401


def test_seller(app):
    c, admin = app.test_client(), app.test_client()
    seller = account(app,"seller")
    uid = c.post("/api/register",json=seller,headers=HEAD).json["data"]["id"]
    assert sign_in(c,seller).status_code == 200
    path = f"/api/users/{uid}"
    assert c.get("/api/dashboard/seller").status_code == 403
    assert c.patch(path,json={"approved":True},headers=HEAD).status_code == 403
    data = account(app,"admin")
    with app.app_context():
        service.register(data,bootstrap=True)
    assert sign_in(admin,data).status_code == 200
    assert admin.get("/api/users").status_code == 200
    assert admin.patch(path,json={"approved":True},headers=HEAD).status_code == 200
    assert c.get("/api/dashboard/seller").status_code == 200
    assert admin.patch(path,json={"active":False},headers=HEAD).status_code == 200
    assert c.get("/api/me").status_code == 401
    assert sign_in(c,seller).status_code == 401
