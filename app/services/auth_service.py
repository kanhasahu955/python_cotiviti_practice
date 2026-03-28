"""Password hashing (PBKDF2) — no extra dependencies."""

from __future__ import annotations

import hashlib
import secrets


def hash_password(plain: str) -> tuple[str, str]:
    salt = secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", plain.encode("utf-8"), salt.encode("ascii"), 120_000).hex()
    return salt, h


def verify_password(plain: str, salt: str, stored_hex: str) -> bool:
    h = hashlib.pbkdf2_hmac("sha256", plain.encode("utf-8"), salt.encode("ascii"), 120_000).hex()
    return h == stored_hex
