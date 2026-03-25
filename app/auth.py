import uuid
import jwt
from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from passlib.context import CryptContext
from sqlalchemy import select

from app.config import ADMIN_DUMMY_ID, JWT_ALGORITHM, JWT_SECRET, USER_DUMMY_ID
from app.db import SessionDep
from app.errors import api_error
from app.models import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, password_hash: str | None) -> bool:
    if not password_hash:
        return False
    return pwd_context.verify(password, password_hash)


def create_token(user_id: str, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "user_id": user_id,
        "role": role,
        "iat": now,
        "exp": now + timedelta(days=2),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError as exc:
        raise api_error(401, "UNAUTHORIZED", "invalid token") from exc


async def ensure_fixed_user(role: str, session) -> uuid.UUID:
    user_id = uuid.UUID(ADMIN_DUMMY_ID if role == "admin" else USER_DUMMY_ID)
    existing = await session.get(User, user_id)
    if existing:
        return user_id

    user = User(
        id=user_id,
        email=f"{role}@avitoroomer.ru",
        role=role,
        password_hash=None,
    )
    session.add(user)
    await session.commit()
    return user_id


async def get_current_user(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    session: SessionDep,
) -> User:
    token = None
    if credentials:
        token = credentials.credentials
    elif "access_token" in request.cookies:
        token = request.cookies.get("access_token")

    if not token:
        raise api_error(401, "UNAUTHORIZED", "missing auth token")

    payload = decode_token(token)

    try:
        user_id = uuid.UUID(payload.get("user_id", ""))
    except ValueError as exc:
        raise api_error(401, "UNAUTHORIZED", "invalid token payload") from exc

    role = payload.get("role")
    if role not in {"admin", "user"}:
        raise api_error(401, "UNAUTHORIZED", "invalid token payload")

    user = await session.get(User, user_id)
    if user is None:
        user = User(id=user_id, email=f"{role}@avitoroomer.ru", role=role, password_hash=None)
        session.add(user)
        await session.commit()
        await session.refresh(user)

    return user


def require_role(user: User, role: str) -> None:
    if user.role != role:
        raise api_error(403, "FORBIDDEN", "forbidden for this role")


async def login_user(email: str, password: str, session) -> str:
    stmt = select(User).where(User.email == email)
    user = await session.scalar(stmt)
    if user is None or not verify_password(password, user.password_hash):
        raise api_error(401, "UNAUTHORIZED", "invalid credentials")
    return create_token(str(user.id), user.role)
