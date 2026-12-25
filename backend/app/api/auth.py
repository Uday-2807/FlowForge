import os
import time
import secrets
import jwt
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel

router = APIRouter()

TOKEN_HOURS = 12


class LoginIn(BaseModel):
    password: str


def auth_enabled():
    return os.environ.get("ADMIN_PASSWORD", "") != ""


@router.post("/auth/login")
def login(body: LoginIn):
    expected = os.environ.get("ADMIN_PASSWORD", "")
    secret = os.environ.get("JWT_SECRET", "")

    if expected == "":
        return {"token": "", "auth": False}
    if secret == "":
        raise HTTPException(status_code=500, detail="server is missing JWT_SECRET")

    if not secrets.compare_digest(body.password.encode(), expected.encode()):
        time.sleep(1)
        raise HTTPException(status_code=401, detail="Wrong password.")

    now = int(time.time())
    payload = {"sub": "admin", "iat": now, "exp": now + TOKEN_HOURS * 3600}
    token = jwt.encode(payload, secret, algorithm="HS256")
    return {"token": token}


def require_login(authorization: str = Header(default="")):
    if not auth_enabled():
        return

    secret = os.environ.get("JWT_SECRET", "")
    if secret == "":
        raise HTTPException(status_code=500, detail="server is missing JWT_SECRET")

    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Please log in.")

    token = authorization[len("Bearer "):]
    try:
        jwt.decode(token, secret, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Your session expired. Please log in again.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid login. Please log in again.")