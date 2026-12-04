"""SQLite persistence. No ORM on purpose: the schema is small enough to read in one screen."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from .config import settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    api_key_hash TEXT NOT NULL UNIQUE,
    plan TEXT NOT NULL DEFAULT 'free',
    queries_used INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS chunks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    source TEXT NOT NULL,
    text TEXT NOT NULL,
    embedding TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS usage_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    kind TEXT NOT NULL,
    detail TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_chunks_user ON chunks(user_id);
CREATE INDEX IF NOT EXISTS idx_documents_user ON documents(user_id);
CREATE INDEX IF NOT EXISTS idx_usage_user ON usage_log(user_id);
"""


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    settings.db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    with connect() as conn:
        conn.executescript(SCHEMA)
        conn.commit()


def create_user(email: str, api_key_hash: str) -> dict:
    with connect() as conn:
        try:
            cur = conn.execute(
                "INSERT INTO users (email, api_key_hash, plan, queries_used, created_at)"
                " VALUES (?, ?, 'free', 0, ?)",
                (email.lower().strip(), api_key_hash, now()),
            )
            conn.commit()
        except sqlite3.IntegrityError as e:
            raise ValueError("email 或 API key 已存在") from e
        row = conn.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)


def get_user_by_key_hash(api_key_hash: str) -> dict | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE api_key_hash = ?", (api_key_hash,)
        ).fetchone()
    return dict(row) if row else None


def get_user(user_id: int) -> dict | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return dict(row) if row else None


def add_document(user_id: int, name: str, chunks: list[dict]) -> int:
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO documents (user_id, name, created_at) VALUES (?, ?, ?)",
            (user_id, name, now()),
        )
        document_id = cur.lastrowid
        conn.executemany(
            "INSERT INTO chunks (document_id, user_id, source, text, embedding)"
            " VALUES (?, ?, ?, ?, ?)",
            [
                (
                    document_id,
                    user_id,
                    name,
                    chunk["text"],
                    json.dumps(chunk["embedding"]),
                )
                for chunk in chunks
            ],
        )
        conn.commit()
    return document_id


def list_documents(user_id: int) -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT d.id, d.name, d.created_at, COUNT(c.id) AS chunks"
            " FROM documents d LEFT JOIN chunks c ON c.document_id = d.id"
            " WHERE d.user_id = ? GROUP BY d.id ORDER BY d.id DESC",
            (user_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def list_chunks(user_id: int) -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, source, text, embedding FROM chunks WHERE user_id = ?",
            (user_id,),
        ).fetchall()
    return [
        {
            "id": row["id"],
            "source": row["source"],
            "text": row["text"],
            "embedding": json.loads(row["embedding"]),
        }
        for row in rows
    ]


def check_quota(user_id: int, free_queries: int) -> tuple[bool, dict]:
    """Check the quota without consuming it, so over-quota requests do not run the model."""
    with connect() as conn:
        row = conn.execute(
            "SELECT plan, queries_used FROM users WHERE id = ?", (user_id,)
        ).fetchone()
    if row is None:
        return False, {"reason": "user_not_found"}
    limit = free_queries if row["plan"] == "free" else None
    if limit is not None and row["queries_used"] >= limit:
        return False, {"reason": "quota_exceeded", "limit": limit, "used": row["queries_used"]}
    return True, {"plan": row["plan"], "used": row["queries_used"], "limit": limit}


def consume_quota(user_id: int, free_queries: int) -> tuple[bool, dict]:
    """Atomically check and increment the query counter."""
    with connect() as conn:
        row = conn.execute(
            "SELECT plan, queries_used FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if row is None:
            return False, {"reason": "user_not_found"}
        limit = free_queries if row["plan"] == "free" else None
        if limit is not None and row["queries_used"] >= limit:
            return False, {"reason": "quota_exceeded", "limit": limit, "used": row["queries_used"]}
        conn.execute(
            "UPDATE users SET queries_used = queries_used + 1 WHERE id = ?", (user_id,)
        )
        conn.execute(
            "INSERT INTO usage_log (user_id, kind, detail, created_at) VALUES (?, 'ask', '', ?)",
            (user_id, now()),
        )
        conn.commit()
        updated = conn.execute(
            "SELECT plan, queries_used FROM users WHERE id = ?", (user_id,)
        ).fetchone()
    return True, {"plan": updated["plan"], "used": updated["queries_used"], "limit": limit}
