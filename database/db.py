import sqlite3
from datetime import datetime
from config import DB_PATH, SCHEMA_PATH


def get_connection() -> sqlite3.Connection:
    """Возвращает соединение с БД с включёнными внешними ключами и Row-фабрикой"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """Создаёт таблицы из schema.sql, если их ещё нет"""
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        schema = f.read()
    with get_connection() as conn:
        conn.executescript(schema)


def fetch_all(sql: str, params: tuple = ()):
    with get_connection() as conn:
        cur = conn.execute(sql, params)
        return [dict(row) for row in cur.fetchall()]


def fetch_one(sql: str, params: tuple = ()):
    with get_connection() as conn:
        cur = conn.execute(sql, params)
        row = cur.fetchone()
        return dict(row) if row else None


def execute(sql: str, params: tuple = ()) -> int:
    with get_connection() as conn:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid


def log_action(username: str, action: str, entity_type: str = "", details: str = ""):
    ts = datetime.now().isoformat(sep=" ", timespec="seconds")
    try:
        execute(
            "INSERT INTO audit_log (timestamp, username, action, entity_type, details) VALUES (?, ?, ?, ?, ?)",
            (ts, username, action, entity_type, details)
        )
    except Exception as e:
        print("Audit log error:", e)