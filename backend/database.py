
import sqlite3
from pathlib import Path

DATABASE_NAME = Path(__file__).resolve().parent / "nexhire.db"


def get_connection():
    connection = sqlite3.connect(str(DATABASE_NAME), timeout=5)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables():
    connection = get_connection()
    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'candidate',
                company_name TEXT,
                job_title TEXT,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        columns = {
            row["name"] for row in connection.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        }
        migrations = {
            "company_name": "ALTER TABLE users ADD COLUMN company_name TEXT",
            "job_title": "ALTER TABLE users ADD COLUMN job_title TEXT",
            "is_active": "ALTER TABLE users ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1",
            "updated_at": "ALTER TABLE users ADD COLUMN updated_at TIMESTAMP",
        }
        for column, statement in migrations.items():
            if column not in columns:
                connection.execute(statement)

        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)"
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_users_role ON users(role)"
        )
        connection.commit()
    finally:
        connection.close()
