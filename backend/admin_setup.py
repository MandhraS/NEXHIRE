import argparse
import getpass

from database import create_tables, get_connection
from security import hash_password


def provision_admin(email: str, full_name: str, password: str) -> None:
    if len(password.encode("utf-8")) < 8:
        raise ValueError("Admin password must contain at least 8 characters.")

    create_tables()
    connection = get_connection()
    try:
        connection.execute(
            """
            INSERT INTO users (
                full_name, email, password_hash, role, is_active
            )
            VALUES (?, ?, ?, 'admin', 1)
            ON CONFLICT(email) DO UPDATE SET
                full_name = excluded.full_name,
                password_hash = excluded.password_hash,
                role = 'admin',
                is_active = 1
            """,
            (full_name, email.lower().strip(), hash_password(password)),
        )
        connection.commit()
    finally:
        connection.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Securely provision a NexHire administrator."
    )
    parser.add_argument("--email", required=True)
    parser.add_argument("--name", required=True)
    args = parser.parse_args()
    password = getpass.getpass("Admin password: ")
    confirmation = getpass.getpass("Confirm admin password: ")
    if password != confirmation:
        raise SystemExit("Passwords do not match.")
    provision_admin(args.email, args.name, password)
    print("Administrator provisioned securely.")
