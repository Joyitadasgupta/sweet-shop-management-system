from fastapi.testclient import TestClient
from backend.main import app
from backend.database import SessionLocal
from backend.models import User

def clear_users():
    db = SessionLocal()
    db.query(User).delete()
    db.commit()
    db.close()


client = TestClient(app)

def test_user_registration():
    clear_users()  

    response = client.post(
        "/api/auth/register",
        json={
            "username": "testuser",
            "email": "testuser@example.com",
            "password": "testpassword"
        }
    )
    assert response.status_code == 201

def test_user_login():
    clear_users()  

    client.post(
        "/api/auth/register",
        json={
            "username": "testuser",
            "email": "testuser@example.com",
            "password": "testpassword"
        }
    )

    response = client.post(
        "/api/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
def test_protected_route_requires_auth():
    response = client.get("/api/protected")
    assert response.status_code == 401
