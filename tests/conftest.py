import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.base import Base
from app.db.session import get_db
from app.main import app as fastapi_app

import app.models

@pytest.fixture(scope="session")
def test_engine():

    development_url = make_url(settings.database_url)

    test_url = development_url.set(
        database="teamflow_test_db"
    )

    # Safety checks
    if (
        test_url.host not in ("localhost", "127.0.0.1")
        or test_url.database != "teamflow_test_db"
        or test_url.database == development_url.database
    ):
        raise RuntimeError("Unsafe test database configuration")

    engine = create_engine(
        test_url,
        pool_pre_ping=True
    )

    yield engine

    engine.dispose()

@pytest.fixture
def client(test_engine):

    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():

        with Session(test_engine) as db:
            yield db

    fastapi_app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(fastapi_app) as test_client:
            yield test_client

    finally:
        fastapi_app.dependency_overrides.pop(get_db, None)

        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def user_data():

    return {
        "full_name": "Test User",
        "email": "testuser@example.com",
        "password": "TestPassword123!"
    }


@pytest.fixture
def registered_user(client, user_data):

    response = client.post(
        "/users/register",
        json=user_data
    )

    assert response.status_code == 201

    return {
        **user_data,
        "id": response.json()["id"]
    }


@pytest.fixture
def auth_headers(client, registered_user):

    response = client.post(
        "/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"]
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }
