"""The public live demo: protected shared accounts, the daily reset and the visitor's address."""
import pytest
from sqlalchemy import func, select
from starlette.requests import Request

from app.core.client_ip import client_ip
from app.core.config import Settings, settings
from app.core.security import verify_password
from app.db import seed as demo_seed
from app.models.business import BusinessProfile
from app.models.user import User, UserRole
from app.services import demo_service
from tests.conftest import TestingSessionLocal

RESET = "/api/v1/cron/reset-demo"


@pytest.fixture
def db():
    session = TestingSessionLocal()
    yield session
    session.close()


@pytest.fixture
def demo(monkeypatch):
    monkeypatch.setattr(settings, "DEMO_MODE", True)
    monkeypatch.setattr(settings, "CRON_SECRET", "s3cret")
    monkeypatch.setattr(demo_service, "upgrade_schema", lambda: None)  # tests build the tables


def _sign_in(client, email):
    r = client.post("/api/v1/auth/login", json={"email": email, "password": demo_seed.DEMO_PASSWORD})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_reset_does_not_exist_outside_demo_mode(client, monkeypatch):
    monkeypatch.setattr(settings, "CRON_SECRET", "s3cret")
    assert client.get(RESET, headers={"Authorization": "Bearer s3cret"}).status_code == 404


def test_reset_needs_the_secret(client, demo, monkeypatch):
    assert client.get(RESET).status_code == 401
    assert client.get(RESET, headers={"Authorization": "Bearer nope"}).status_code == 401
    monkeypatch.setattr(settings, "CRON_SECRET", None)
    assert client.get(RESET, headers={"Authorization": "Bearer None"}).status_code == 404


def test_reset_refuses_to_wipe_outside_demo_mode(db):
    demo_seed.seed(db)
    before = db.scalar(select(func.count(User.id)))
    with pytest.raises(RuntimeError):
        demo_service.reset_demo(db)
    assert db.scalar(select(func.count(User.id))) == before


def test_reset_removes_visitors_and_restores_the_demo(client, demo, db):
    headers = {"Authorization": "Bearer s3cret"}
    assert client.get(RESET, headers=headers).status_code == 200
    places = db.scalar(select(func.count(BusinessProfile.id)))
    assert places > 10
    db.add(User(email="visitor@example.com", full_name="Visitor", role=UserRole.customer))
    db.commit()
    assert client.get(RESET, headers=headers).status_code == 200
    db.expire_all()
    assert db.scalar(select(User).where(User.email == "visitor@example.com")) is None
    assert db.scalar(select(func.count(BusinessProfile.id))) == places


def test_the_public_password_never_opens_the_admin_account(demo, db, monkeypatch):
    demo_service.reset_demo(db)
    admins = select(User).where(User.role == UserRole.admin)
    for admin in db.scalars(admins):
        assert not verify_password(demo_seed.DEMO_PASSWORD, admin.hashed_password)
    monkeypatch.setattr(settings, "DEMO_ADMIN_PASSWORD", "only-the-team-knows")
    demo_service.reset_demo(db)
    for admin in db.scalars(admins):
        assert verify_password("only-the-team-knows", admin.hashed_password)


def test_shared_accounts_cannot_be_deleted_or_change_role(client, demo, db):
    demo_service.reset_demo(db)
    headers = _sign_in(client, demo_seed.CUSTOMER_EMAIL)
    r = client.request("DELETE", "/api/v1/users/me", headers=headers,
                       json={"password": demo_seed.DEMO_PASSWORD})
    assert r.status_code == 403
    assert client.post("/api/v1/users/me/become-owner", headers=headers).status_code == 403
    assert client.get("/api/v1/users/me", headers=headers).json()["role"] == "customer"


def test_seeded_accounts_are_not_locked_outside_demo_mode(client, db):
    demo_seed.seed(db)
    headers = _sign_in(client, demo_seed.CUSTOMER_EMAIL)
    assert client.post("/api/v1/users/me/become-owner", headers=headers).status_code == 200


def _request(**headers):
    return Request({"type": "http", "client": ("10.0.0.1", 1), "headers": [
        (k.replace("_", "-").encode(), v.encode()) for k, v in headers.items()]})


def test_proxy_headers_count_only_when_trusted(monkeypatch):
    request = _request(x_forwarded_for="203.0.113.9, 10.0.0.2")
    assert client_ip(request) == "10.0.0.1"
    monkeypatch.setattr(settings, "TRUST_PROXY_HEADERS", True)
    assert client_ip(request) == "203.0.113.9"
    assert client_ip(_request(x_real_ip="203.0.113.7")) == "203.0.113.7"
    assert client_ip(_request()) == "10.0.0.1"


def test_database_url_names_the_installed_driver():
    for scheme in ("postgres", "postgresql", "postgresql+psycopg2"):
        assert Settings(DATABASE_URL=f"{scheme}://u:p@h/db").DATABASE_URL == "postgresql+psycopg2://u:p@h/db"
    assert Settings(DATABASE_URL="sqlite://").DATABASE_URL == "sqlite://"
