"""Minimal API-key auth. Keys are shown once and stored as SHA-256 hashes."""

import hashlib
import secrets

from fastapi import Header, HTTPException

from . import db

KEY_PREFIX = "dq_"


def hash_key(api_key: str) -> str:
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()


def new_api_key() -> str:
    return KEY_PREFIX + secrets.token_urlsafe(32)


def require_user(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=401,
            detail={"code": "missing_api_key", "message": "请使用 Authorization: Bearer <key>"},
        )
    api_key = authorization.split(" ", 1)[1].strip()
    if not api_key.startswith(KEY_PREFIX):
        raise HTTPException(status_code=401, detail={"code": "invalid_api_key"})
    user = db.get_user_by_key_hash(hash_key(api_key))
    if user is None:
        raise HTTPException(status_code=401, detail={"code": "invalid_api_key"})
    return user
