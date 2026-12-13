from typing import Optional
from pydantic import BaseModel, Field


class CitizenRegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=80, pattern="^[a-zA-Z0-9_.-]+$")
    full_name: str = Field(..., min_length=2, max_length=150)
    email: Optional[str] = Field(None, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=1, max_length=128)


class UserOut(BaseModel):
    id: int
    username: str
    full_name: str
    email: Optional[str] = None
    role: str
    is_active: bool


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
