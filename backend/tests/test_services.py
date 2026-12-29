"""Unit tests for business logic services."""

import re
from pathlib import Path

import pytest

from app.core.config import Settings
from app.services.auth_service import AuthService
from app.schemas.user import UserCreate


@pytest.mark.asyncio
async def test_register_new_user(db_session):
    service = AuthService(db_session)
    payload = UserCreate(
        email="new@example.com",
        username="newuser",
        password="securepassword123",
        full_name="New User",
    )
    user = await service.register(payload)
    assert user.email == payload.email
    assert user.username == payload.username
    assert user.hashed_password != payload.password  # must be hashed


@pytest.mark.asyncio
async def test_register_duplicate_user(db_session):
    from fastapi import HTTPException
    service = AuthService(db_session)
    payload = UserCreate(email="dup@example.com", username="dupuser", password="pass1234")
    await service.register(payload)

    with pytest.raises(HTTPException) as exc:
        await service.register(payload)
    assert exc.value.status_code == 400


@pytest.mark.asyncio
async def test_login_wrong_password(db_session):
    from fastapi import HTTPException
    service = AuthService(db_session)
    payload = UserCreate(email="login@example.com", username="loginuser", password="correctpass")
    await service.register(payload)

    with pytest.raises(HTTPException) as exc:
        await service.login("loginuser", "wrongpass")
    assert exc.value.status_code == 401


def test_the_key_from_the_example_file_is_refused():
    example = (Path(__file__).parents[2] / ".env.example").read_text(encoding="utf-8")
    key = re.search(r"^SECRET_KEY=(\S+)", example, re.MULTILINE)[1]
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        Settings(_env_file=None, DEBUG=False, SECRET_KEY=key).assert_secure_for_runtime()
    Settings(_env_file=None, DEBUG=False, SECRET_KEY="x" * 40).assert_secure_for_runtime()
