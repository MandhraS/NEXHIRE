import sqlite3

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from config import FRONTEND_ORIGIN
from database import create_tables, get_connection
from dependencies import get_current_user, require_role
from models import public_user
from schemas import (
    CandidateRegisterRequest,
    HRRegisterRequest,
    LoginRequest,
    RegisterRequest,
)
from security import create_access_token, hash_password, verify_password

app = FastAPI(
    title="NexHire API",
    description="Backend API for the NexHire job platform",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        FRONTEND_ORIGIN,
        "http://localhost:4200",
        "http://127.0.0.1:4200",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

create_tables()


@app.get("/")
def home():
    return {"message": "Welcome to NexHire API!", "status": "Backend is running"}


@app.get("/health")
@app.get("/api/health")
def health_check():
    return {"status": "healthy"}


def insert_user(full_name: str, email: str, password: str, role: str,
                company_name: str | None = None, job_title: str | None = None):
    if len(password.encode("utf-8")) > 72:
        raise HTTPException(status_code=400, detail="Password is too long.")

    connection = get_connection()
    try:
        cursor = connection.execute(
            """
            INSERT INTO users (
                full_name, email, password_hash, role,
                company_name, job_title, is_active
            )
            VALUES (?, ?, ?, ?, ?, ?, 1)
            """,
            (
                full_name.strip(),
                email.lower().strip(),
                hash_password(password),
                role,
                company_name,
                job_title,
            ),
        )
        connection.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered.",
        )
    finally:
        connection.close()


@app.post("/api/auth/register/candidate", status_code=201)
def register_candidate(user: CandidateRegisterRequest):
    if not user.accept_terms:
        raise HTTPException(status_code=400, detail="Terms must be accepted.")
    user_id = insert_user(
        user.full_name,
        str(user.email),
        user.password,
        "candidate",
    )
    return {"message": "Candidate registration successful.", "user_id": user_id}


@app.post("/api/auth/register/hr", status_code=201)
def register_hr(user: HRRegisterRequest):
    user_id = insert_user(
        user.full_name,
        str(user.work_email),
        user.password,
        "hr",
        user.company_name.strip(),
        user.job_title.strip(),
    )
    return {"message": "HR registration successful.", "user_id": user_id}


# Backward compatibility for the original demo endpoint.
@app.post("/register", status_code=201)
def register_user_legacy(user: RegisterRequest):
    if not user.accept_terms:
        raise HTTPException(status_code=400, detail="Terms must be accepted.")
    user_id = insert_user(
        user.full_name,
        str(user.email),
        user.password,
        "candidate",
    )
    return {"message": "Registration successful!", "user_id": user_id}


def login_user(request: LoginRequest, allowed_roles: tuple[str, ...]):
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (str(request.email).lower().strip(),),
        ).fetchone()
    finally:
        connection.close()

    if (
        row is None
        or not row["is_active"]
        or row["role"] not in allowed_roles
        or not verify_password(request.password, row["password_hash"])
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token = create_access_token(row["id"], row["role"])
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": public_user(row),
    }


@app.post("/api/auth/login/candidate")
def login_candidate(request: LoginRequest):
    return login_user(request, ("candidate", "job_seeker"))


@app.post("/api/auth/login/hr")
def login_hr(request: LoginRequest):
    return login_user(request, ("hr",))


@app.post("/api/auth/login/admin")
def login_admin(request: LoginRequest):
    return login_user(request, ("admin",))


@app.get("/api/auth/me")
def current_user(user: dict = Depends(get_current_user)):
    return {"user": user}


@app.post("/api/auth/logout")
def logout():
    # Bearer JWTs are stateless. This endpoint confirms logout to the client,
    # but the token remains cryptographically valid until it expires unless
    # server-side revocation/token versioning is added.
    return {"message": "Logged out. Remove the access token from the client."}


@app.get("/api/admin/users")
def list_users_for_admin(user: dict = Depends(require_role("admin"))):
    connection = get_connection()
    try:
        rows = connection.execute(
            """
            SELECT id, full_name, email, role, company_name, job_title,
                   is_active, created_at
            FROM users
            ORDER BY created_at DESC
            """
        ).fetchall()
    finally:
        connection.close()
    return {"users": [dict(row) for row in rows], "requested_by": user["id"]}
