import pytest
from pydantic import ValidationError
from datetime import datetime
from uuid import uuid4

from app.models.user import User
from app.schemas.user import UserCreate, UserRead


def test_hash_and_verify_password_round_trip():
    raw_password = "StrongPass123"
    hashed_password = User.hash_password(raw_password)

    assert hashed_password != raw_password
    assert User.verify_password_hash(raw_password, hashed_password) is True
    assert User.verify_password_hash("WrongPass123", hashed_password) is False


def test_user_create_schema_valid_payload():
    payload = {
        "username": "schemauser",
        "email": "schema.user@example.com",
        "password": "StrongPass123",
    }
    data = UserCreate.model_validate(payload)
    assert data.username == "schemauser"
    assert str(data.email) == "schema.user@example.com"


def test_user_create_schema_invalid_email():
    payload = {
        "username": "schemauser",
        "email": "not-an-email",
        "password": "StrongPass123",
    }
    with pytest.raises(ValidationError):
        UserCreate.model_validate(payload)


def test_user_read_excludes_password_hash_field():
    user = User(
        id=uuid4(),
        username="reader",
        email="reader@example.com",
        password_hash=User.hash_password("StrongPass123"),
        first_name="Reader",
        last_name="User",
        is_active=True,
        is_verified=False,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    user_read = UserRead.model_validate(user)
    dumped = user_read.model_dump()

    assert "password_hash" not in dumped
    assert dumped["username"] == "reader"


def test_password_property_alias_round_trip():
    user = User(
        username="aliasuser",
        email="alias.user@example.com",
        password_hash="initial-hash",
        first_name="Alias",
        last_name="User",
    )

    assert user.password == "initial-hash"
    user.password = "updated-hash"
    assert user.password_hash == "updated-hash"
