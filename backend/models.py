
"""Lightweight sqlite3 row helpers.

SQLAlchemy is intentionally not used because its compiled extension is blocked
in the target Windows environment.
"""

from typing import Any


def public_user(row: Any) -> dict:
    return {
        "id": row["id"],
        "full_name": row["full_name"],
        "email": row["email"],
        "role": row["role"],
        "company_name": row["company_name"] if "company_name" in row.keys() else None,
        "job_title": row["job_title"] if "job_title" in row.keys() else None,
        "is_active": bool(row["is_active"]),
        "created_at": row["created_at"],
    }
