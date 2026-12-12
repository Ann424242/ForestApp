import hashlib
import secrets
from database.db import fetch_all, fetch_one, execute


def _hash(password: str, salt: str) -> str:
    """Возвращает хеш пароля с солью"""
    return hashlib.sha256((password + salt).encode("utf-8")).hexdigest()


def _make_salt() -> str:
    return secrets.token_hex(16)


def authenticate(username: str, password: str):
    user = fetch_one(
        "SELECT * FROM users WHERE username = ?", (username.strip(),)
    )
    if not user:
        return None
    
    stored_hash = user["password_hash"]
    
    if ":" in stored_hash:
        salt, hash_part = stored_hash.split(":", 1)
        if _hash(password, salt) == hash_part:
            return user
    else:
        if hashlib.sha256(password.encode("utf-8")).hexdigest() == stored_hash:
            return user
            
    return None


def list_all():
    return fetch_all("SELECT id, username, role FROM users ORDER BY username")


def get(rec_id: int):
    return fetch_one("SELECT id, username, role FROM users WHERE id=?", (rec_id,))


def add(username: str, password: str, role: str = "user") -> int:
    salt = _make_salt()
    hashed = f"{salt}:{_hash(password, salt)}"
    return execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username.strip(), hashed, role),
    )


def update(rec_id: int, username: str, role: str, password: str = None) -> None:
    if password:
        salt = _make_salt()
        hashed = f"{salt}:{_hash(password, salt)}"
        execute(
            "UPDATE users SET username=?, password_hash=?, role=? WHERE id=?",
            (username.strip(), hashed, role, rec_id),
        )
    else:
        execute(
            "UPDATE users SET username=?, role=? WHERE id=?",
            (username.strip(), role, rec_id),
        )


def delete(rec_id: int) -> None:
    execute("DELETE FROM users WHERE id=?", (rec_id,))