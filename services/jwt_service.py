import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
from dotenv import load_dotenv

load_dotenv()

ALGORITHM = "HS256"
TOKEN_LIFETIME = timedelta(hours=8)
TOKEN_FILE = Path.home() / ".epicevents_token"


def _get_secret():
    secret = os.getenv("JWT_SECRET")
    if not secret:
        raise RuntimeError("JWT_SECRET est absent du fichier .env")
    return secret


def create_token(collaborator_id):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(collaborator_id),  # PyJWT exige une chaîne pour "sub"
        "iat": now,
        "exp": now + TOKEN_LIFETIME,
    }
    return jwt.encode(payload, _get_secret(), algorithm=ALGORITHM)


def get_user_if_token_valid(token):
    try:
        payload = jwt.decode(
            token,
            _get_secret(),
            algorithms=[ALGORITHM],
            options={"require": ["exp"]},
        )
        return int(payload["sub"])
    except jwt.InvalidTokenError:  # inclut ExpiredSignatureError
        return False


def save_token(token):
    TOKEN_FILE.write_text(token)


def load_token():
    if TOKEN_FILE.exists():
        return TOKEN_FILE.read_text().strip()
    return None


def delete_token():
    TOKEN_FILE.unlink(missing_ok=True)
