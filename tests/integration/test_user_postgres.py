import os

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.models.user import Base as ModelBase
from app.models.user import User


pytestmark = [
    pytest.mark.postgres,
    pytest.mark.skipif(
        os.getenv("RUN_POSTGRES_TESTS") != "1",
        reason="Set RUN_POSTGRES_TESTS=1 to run PostgreSQL integration tests.",
    ),
]


@pytest.fixture(scope="module")
def postgres_session():
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        pytest.skip("DATABASE_URL is required for PostgreSQL integration tests")

    engine = create_engine(database_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    ModelBase.metadata.drop_all(bind=engine)
    ModelBase.metadata.create_all(bind=engine)

    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        ModelBase.metadata.drop_all(bind=engine)
        engine.dispose()


def test_postgres_enforces_unique_email(postgres_session):
    first = User(
        username="pguser1",
        email="pg.unique@example.com",
        password_hash=User.hash_password("StrongPass123"),
        first_name="Pg",
        last_name="User1",
    )
    second = User(
        username="pguser2",
        email="pg.unique@example.com",
        password_hash=User.hash_password("StrongPass123"),
        first_name="Pg",
        last_name="User2",
    )

    postgres_session.add(first)
    postgres_session.commit()

    postgres_session.add(second)
    with pytest.raises(IntegrityError):
        postgres_session.commit()
    postgres_session.rollback()


def test_postgres_register_rejects_invalid_email(postgres_session):
    with pytest.raises(ValueError):
        User.register(
            postgres_session,
            {
                "username": "bademailuser",
                "email": "not-an-email",
                "password": "StrongPass123",
                "first_name": "Bad",
                "last_name": "Email",
            },
        )


def test_postgres_register_hashes_password_and_sets_timestamp(postgres_session):
    user = User.register(
        postgres_session,
        {
            "username": "pgnewuser",
            "email": "pg.newuser@example.com",
            "password": "StrongPass123",
            "first_name": "Postgres",
            "last_name": "Tester",
        },
    )
    postgres_session.commit()
    postgres_session.refresh(user)

    assert user.password_hash != "StrongPass123"
    assert user.verify_password("StrongPass123") is True
    assert user.created_at is not None
