from datetime import timedelta

import pytest

from controllers.authentication_controller import authenticate
from services import jwt_service
from services.security import hash_password, verify_password


@pytest.fixture(autouse=True)
def test_secret(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "cle-secrete-uniquement-pour-les-tests")


def test_password_is_hashed():
    assert hash_password("secret") != "secret"


def test_verify_password():
    password_hash = hash_password("secret")
    assert verify_password(password_hash, "secret") is True
    assert verify_password(password_hash, "mauvais") is False


def test_authenticate_valid(session, collaborators):
    user = authenticate(session, "mrgestion@epicevents.com", "secret")
    assert user == collaborators["gestion"]


def test_authenticate_wrong_password(session, collaborators):
    assert authenticate(session, "mrgestion@epicevents.com", "faux") is None


def test_authenticate_unknown_email(session, collaborators):
    assert authenticate(session, "inconnu@epicevents.com", "secret") is None


def test_valid_token():
    token = jwt_service.create_token(1)
    assert jwt_service.get_user_if_token_valid(token) == 1


def test_invalid_token():
    assert jwt_service.get_user_if_token_valid("faux.jeton") is False


def test_expired_token(monkeypatch):
    monkeypatch.setattr(jwt_service, "TOKEN_LIFETIME", timedelta(seconds=0))
    token = jwt_service.create_token(1)
    assert jwt_service.get_user_if_token_valid(token) is False
