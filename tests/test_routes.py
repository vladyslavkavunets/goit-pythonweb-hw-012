import pytest
from unittest.mock import MagicMock, patch


def test_signup(client):
    with patch("email_utils.send_email") as mock_send_email:
        response = client.post(
            "/auth/signup",
            json={"email": "newuser@example.com", "password": "password123"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "newuser@example.com"
        assert data["confirmed"] == False


def test_login(client, test_user):
    response = client.post(
        "/auth/login", data={"username": test_user.email, "password": "testpassword"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_create_contact(client, token):
    response = client.post(
        "/contacts/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "first_name": "Test",
            "last_name": "User",
            "email": "testcontact@mail.com",
            "phone": "123456789",
            "birthday": "2000-01-01",
        },
    )
    assert response.status_code == 201
    assert response.json()["first_name"] == "Test"


def test_get_contacts(client, token):
    response = client.get("/contacts/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert isinstance(response.json(), list)
