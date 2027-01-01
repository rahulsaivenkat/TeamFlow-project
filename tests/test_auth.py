from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User

def test_register_user(client, user_data, test_engine):

    response = client.post(
        "/users/register",
        json=user_data
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == user_data["email"]
    assert data["full_name"] == user_data["full_name"]
    assert data["is_active"] is True

    assert "password" not in data
    assert "hashed_password" not in data

    # Verify the stored password
    with Session(test_engine) as db:

        user = db.scalar(
            select(User).where(
                User.email == user_data["email"]
            )
        )

        assert user is not None
        assert user.hashed_password != user_data["password"]


def test_duplicate_registration(
    client,
    registered_user
):

    response = client.post(
        "/users/register",
        json={
            "full_name": "Another User",
            "email": registered_user["email"],
            "password": "AnotherPassword123!"
        }
    )

    assert response.status_code == 409
    assert response.json()["code"] == "conflict"


def test_invalid_registration(client):

    response = client.post(
        "/users/register",
        json={
            "full_name": "Test User",
            "email": "invalid-email",
            "password": "123"
        }
    )

    assert response.status_code == 422

    data = response.json()

    assert data["code"] == "validation_error"
    assert len(data["errors"]) >= 2


def test_login_success(client, registered_user):

    response = client.post(
        "/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"]
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert isinstance(data["access_token"], str)
    assert data["access_token"]
    assert data["token_type"] == "bearer"


def test_login_wrong_password(
    client,
    registered_user
):

    response = client.post(
        "/auth/login",
        json={
            "email": registered_user["email"],
            "password": "IncorrectPassword123!"
        }
    )

    assert response.status_code == 401
    assert response.json()["code"] == "unauthorized"


def test_login_nonexistent_user(client):

    response = client.post(
        "/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 401
    assert response.json()["code"] == "unauthorized"


def test_get_current_user(
    client,
    registered_user,
    auth_headers
):

    response = client.get(
        "/users/me",
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == registered_user["id"]
    assert data["email"] == registered_user["email"]
    assert data["full_name"] == registered_user["full_name"]


def test_invalid_token(client):

    response = client.get(
        "/users/me",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401
    assert response.json()["code"] == "unauthorized"