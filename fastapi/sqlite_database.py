"""Cria e popula o database.db usando sqlite3.

Uso: python sqlite_database.py
Apaga o banco antigo e recria tudo do zero.
"""
import sqlite3
from pathlib import Path

import bcrypt

DB_PATH = Path(__file__).resolve().parent / "database.db"

SCHEMA = """
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL,
    hashed_password TEXT NOT NULL,
    disabled INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id INTEGER NOT NULL REFERENCES users(id),
    text TEXT NOT NULL,
    predicted_intent TEXT NOT NULL,
    confidence REAL NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX ix_predictions_owner_id ON predictions(owner_id);
"""

# Senhas de exemplo, só para rodar e corrigir o trabalho.
USERS = [
    ("admin", "admin@example.com", "AdminInfnet2026!"),
    ("fernanda", "fernanda@example.com", "Fernanda2026!"),
]

PREDICTIONS = [
    ("admin", "I cannot connect to the remote server, error 504.", "Technical issue", 0.90),
    ("admin", "Please cancel my subscription and delete my data.", "Cancellation request", 0.90),
    ("fernanda", "I was charged twice on my last invoice.", "Billing inquiry", 0.90),
    ("fernanda", "I want my money back for the defective headphones.", "Refund request", 0.90),
]


def create_database(path: Path = DB_PATH) -> None:
    path.unlink(missing_ok=True)
    conn = sqlite3.connect(path)
    try:
        conn.executescript(SCHEMA)
        ids = {}
        for username, email, password in USERS:
            hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
            cur = conn.execute(
                "INSERT INTO users (username, email, hashed_password) VALUES (?, ?, ?)",
                (username, email, hashed),
            )
            ids[username] = cur.lastrowid
        for username, text, intent, conf in PREDICTIONS:
            conn.execute(
                "INSERT INTO predictions (owner_id, text, predicted_intent, confidence, created_at) "
                "VALUES (?, ?, ?, ?, datetime('now'))",
                (ids[username], text, intent, conf),
            )
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    create_database()
    print(f"Banco criado em {DB_PATH}")
