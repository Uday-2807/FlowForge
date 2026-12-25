import time
import jwt
import pytest
from fastapi import HTTPException
from app.api.auth import login, require_login, LoginIn


@pytest.fixture
def configured(monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "pw")
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setattr("app.api.auth.time.sleep", lambda seconds: None)


def test_no_password_configured_means_open(monkeypatch):
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)
    assert require_login("") is None


def test_right_password_gives_a_working_token(configured):
    token = login(LoginIn(password="pw"))["token"]
    assert require_login("Bearer " + token) is None


def test_wrong_password_is_rejected(configured):
    with pytest.raises(HTTPException) as info:
        login(LoginIn(password="nope"))
    assert info.value.status_code == 401


def test_missing_token_is_rejected(configured):
    with pytest.raises(HTTPException) as info:
        require_login("")
    assert info.value.status_code == 401


def test_garbage_token_is_rejected(configured):
    with pytest.raises(HTTPException):
        require_login("Bearer not-a-real-token")


def test_expired_token_is_rejected(configured):
    old = int(time.time()) - 100
    token = jwt.encode({"sub": "admin", "exp": old}, "test-secret", algorithm="HS256")
    with pytest.raises(HTTPException):
        require_login("Bearer " + token)


def test_token_signed_with_another_secret_is_rejected(configured):
    token = jwt.encode({"sub": "admin", "exp": int(time.time()) + 100}, "other-secret", algorithm="HS256")
    with pytest.raises(HTTPException):
        require_login("Bearer " + token)