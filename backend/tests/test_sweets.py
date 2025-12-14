from fastapi.testclient import TestClient
from backend.main import app
from backend.database import SessionLocal
from backend.models import Sweet, User
from backend.security import hash_password

client = TestClient(app)

def clear_db():
    db = SessionLocal()
    db.query(Sweet).delete()
    db.query(User).delete()
    db.commit()
    db.close()

def get_token():
    clear_db()

    client.post(
        "/api/auth/register",
        json={
            "username": "admin",
            "email": "admin@example.com",
            "password": "adminpass"
        }
    )

    login = client.post(
        "/api/auth/login",
        json={
            "username": "admin",
            "password": "adminpass"
        }
    )

    return login.json()["access_token"]

def test_create_sweet():
    token = get_token()

    response = client.post(
        "/api/sweets",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Ladoo",
            "category": "Indian",
            "price": 10.5,
            "quantity": 100
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Ladoo"

def test_list_sweets():
    token = get_token()

    
    client.post(
        "/api/sweets",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Barfi",
            "category": "Indian",
            "price": 15.0,
            "quantity": 50
        }
    )

    response = client.get(
        "/api/sweets",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) >= 1

def test_update_sweet():
    token = get_token()

    # create sweet
    create = client.post(
        "/api/sweets",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Jalebi",
            "category": "Indian",
            "price": 20.0,
            "quantity": 40
        }
    )

    sweet_id = create.json()["id"]

    # update sweet
    response = client.put(
        f"/api/sweets/{sweet_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Jalebi Special",
            "category": "Indian",
            "price": 25.0,
            "quantity": 30
        }
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Jalebi Special"

def test_delete_sweet_admin_only():
    clear_db()

    # create admin user
    client.post(
        "/api/auth/register",
        json={
            "username": "admin",
            "email": "admin@example.com",
            "password": "adminpass"
        }
    )

    # manually set role to admin
    db = SessionLocal()
    admin = db.query(User).filter(User.username == "admin").first()
    admin.role = "admin"
    db.commit()
    db.close()

    # login admin
    login = client.post(
        "/api/auth/login",
        json={
            "username": "admin",
            "password": "adminpass"
        }
    )

    token = login.json()["access_token"]

    # create sweet
    create = client.post(
        "/api/sweets",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Rasgulla",
            "category": "Indian",
            "price": 18.0,
            "quantity": 60
        }
    )

    sweet_id = create.json()["id"]

    # delete sweet
    response = client.delete(
        f"/api/sweets/{sweet_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200

def test_purchase_sweet():
    token = get_token()

    # create sweet
    create = client.post(
        "/api/sweets",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Peda",
            "category": "Indian",
            "price": 12.0,
            "quantity": 10
        }
    )

    sweet_id = create.json()["id"]

    # purchase sweet
    response = client.post(
        f"/api/sweets/{sweet_id}/purchase",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["quantity"] == 9

def test_restock_sweet_admin_only():
    clear_db()

    # create admin
    client.post(
        "/api/auth/register",
        json={
            "username": "admin",
            "email": "admin@example.com",
            "password": "adminpass"
        }
    )

    # set role = admin
    db = SessionLocal()
    admin = db.query(User).filter(User.username == "admin").first()
    admin.role = "admin"
    db.commit()
    db.close()

    # login admin
    login = client.post(
        "/api/auth/login",
        json={
            "username": "admin",
            "password": "adminpass"
        }
    )

    token = login.json()["access_token"]

    # create sweet
    create = client.post(
        "/api/sweets",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Mysore Pak",
            "category": "Indian",
            "price": 30.0,
            "quantity": 5
        }
    )

    sweet_id = create.json()["id"]

    # restock sweet
    response = client.post(
        f"/api/sweets/{sweet_id}/restock",
        headers={"Authorization": f"Bearer {token}"},
        json={"quantity": 10}
    )

    assert response.status_code == 200
    assert response.json()["quantity"] == 15
