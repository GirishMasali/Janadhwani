from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import get_db_session
from backend.app.core.auth import create_access_token, get_current_user
from backend.app.core.security import get_password_hash, verify_password
from backend.app.models.user import User
from backend.app.schemas.auth import (
    AuthTokenResponse,
    CitizenRegisterRequest,
    LoginRequest,
    UserOut,
)

router = APIRouter()


@router.post(
    "/register",
    response_model=AuthTokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new citizen account",
)
async def register_citizen(
    payload: CitizenRegisterRequest,
    db: AsyncSession = Depends(get_db_session),
):
    username_clean = payload.username.strip().lower()
    existing = await db.execute(select(User).filter(User.username == username_clean))
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username is already registered.",
        )

    email_clean = payload.email.strip().lower() if payload.email and payload.email.strip() else None
    if email_clean:
        existing_email = await db.execute(select(User).filter(User.email == email_clean))
        if existing_email.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email address is already registered.",
            )

    new_user = User(
        username=username_clean,
        email=email_clean,
        hashed_password=get_password_hash(payload.password),
        full_name=payload.full_name.strip(),
        role="citizen",
        is_active=True,
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    token = create_access_token(subject=new_user.username, role=new_user.role)
    return AuthTokenResponse(
        access_token=token,
        user=UserOut(
            id=new_user.id,
            username=new_user.username,
            full_name=new_user.full_name,
            email=new_user.email,
            role=new_user.role,
            is_active=new_user.is_active,
        ),
    )


@router.post(
    "/login",
    response_model=AuthTokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Authenticate citizen or municipal officer",
)
async def login(
    payload: LoginRequest,
    db: AsyncSession = Depends(get_db_session),
):
    username_clean = payload.username.strip().lower()
    res = await db.execute(select(User).filter(User.username == username_clean))
    user = res.scalar_one_or_none()

    if not user or not user.is_active or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
        )

    token = create_access_token(subject=user.username, role=user.role)
    return AuthTokenResponse(
        access_token=token,
        user=UserOut(
            id=user.id,
            username=user.username,
            full_name=user.full_name,
            email=user.email,
            role=user.role,
            is_active=user.is_active,
        ),
    )


@router.get(
    "/me",
    response_model=UserOut,
    status_code=status.HTTP_200_OK,
    summary="Get current authenticated user profile",
)
async def get_me(current_user: User = Depends(get_current_user)):
    return UserOut(
        id=current_user.id,
        username=current_user.username,
        full_name=current_user.full_name,
        email=current_user.email,
        role=current_user.role,
        is_active=current_user.is_active,
    )


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    summary="Logout current session",
)
async def logout():
    return {"message": "Logged out successfully."}
