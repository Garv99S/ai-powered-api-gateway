import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.services.user_store import user_store

router = APIRouter(prefix="/auth", tags=["Authentication"])


bearer_scheme = HTTPBearer(auto_error=False)


# Request models


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)

    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    username: str

    password: str


# Registration


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(request: RegisterRequest):

    username = request.username.strip().lower()

    if not username:
        raise HTTPException(status_code=400, detail="Username cannot be empty")

    existing_user = user_store.get_user(username)

    if existing_user:
        raise HTTPException(status_code=409, detail="Username already exists")

    hashed_password = hash_password(request.password)

    user_store.create_user(username=username, hashed_password=hashed_password)

    return {"message": "User registered successfully", "username": username}


# Login


@router.post("/login")
async def login(request: LoginRequest):

    username = request.username.strip().lower()

    user = user_store.get_user(username)

    if not user or not verify_password(request.password, user["hashed_password"]):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(username)

    return {"access_token": access_token, "token_type": "bearer"}


# Authentication dependency


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
):

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = decode_access_token(credentials.credentials)

        username = payload.get("sub")

        if not username:
            raise jwt.InvalidTokenError("Missing subject")

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = user_store.get_user(username)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User no longer exists",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {"username": username}


# Current authenticated user


@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):

    return current_user
