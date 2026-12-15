
from pydantic import BaseModel, EmailStr, Field


class CandidateRegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    accept_terms: bool


class HRRegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    work_email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    company_name: str = Field(min_length=2, max_length=150)
    job_title: str = Field(min_length=2, max_length=100)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class RegisterRequest(CandidateRegisterRequest):
    """Backward-compatible request for the existing /register endpoint."""
