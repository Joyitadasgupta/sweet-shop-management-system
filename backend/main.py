from typing import List
from routes import admin

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import SessionLocal

from database import create_tables, get_db, SessionLocal
from models import User, Sweet
from schemas import (
    UserCreate,
    UserLogin,
    SweetCreate,
    SweetResponse
)
from security import hash_password, verify_password
from jwt_utils import create_access_token
from auth_dependencies import get_current_user
from routes.auth import router as auth_router
from routes.sweets import router as sweets_router
from routes.admin import router as admin_router

app = FastAPI()
app.include_router(admin.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allow all for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

create_tables()

@app.get("/")
def root():
    return {"message": "Sweet Shop API is running"}

app.include_router(auth_router)
app.include_router(sweets_router)
app.include_router(admin_router)

@app.post("/api/auth/register", status_code=status.HTTP_201_CREATED)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    # Check if user already exists
    existing_user = db.query(User).filter(
        (User.username == user.username) | (User.email == user.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="User already exists"
        )

    new_user = User(
        username=user.username,
        email=user.email,
        password=hash_password(user.password),
        role="user"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User registered successfully"}
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Depends

@app.post("/api/auth/login")
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    db_user = db.query(User).filter(
        User.username == form_data.username
    ).first()

    if not db_user or not verify_password(form_data.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token(
        data={"sub": db_user.username}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@app.get("/api/protected")
def protected_route(current_user=Depends(get_current_user)):
    return {
        "message": "You are authenticated",
        "username": current_user.username
    }

@app.post("/api/sweets", response_model=SweetResponse, status_code=201)
def create_sweet(
    sweet: SweetCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    new_sweet = Sweet(
        name=sweet.name,
        category=sweet.category,
        price=sweet.price,
        quantity=sweet.quantity
    )

    db.add(new_sweet)
    db.commit()
    db.refresh(new_sweet)

    return new_sweet

@app.get("/api/sweets", response_model=List[SweetResponse])
def list_sweets(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    sweets = db.query(Sweet).all()
    return sweets

@app.put("/api/sweets/{sweet_id}", response_model=SweetResponse)
def update_sweet(
    sweet_id: int,
    sweet: SweetCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    db_sweet = db.query(Sweet).filter(Sweet.id == sweet_id).first()

    if not db_sweet:
        raise HTTPException(
            status_code=404,
            detail="Sweet not found"
        )

    db_sweet.name = sweet.name
    db_sweet.category = sweet.category
    db_sweet.price = sweet.price
    db_sweet.quantity = sweet.quantity

    db.commit()
    db.refresh(db_sweet)

    return db_sweet

@app.delete("/api/sweets/{sweet_id}")
def delete_sweet(
    sweet_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Admin check
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can delete sweets"
        )

    sweet = db.query(Sweet).filter(Sweet.id == sweet_id).first()

    if not sweet:
        raise HTTPException(
            status_code=404,
            detail="Sweet not found"
        )

    db.delete(sweet)
    db.commit()

    return {"message": "Sweet deleted successfully"}

@app.post("/api/sweets/{sweet_id}/purchase", response_model=SweetResponse)
def purchase_sweet(
    sweet_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    sweet = db.query(Sweet).filter(Sweet.id == sweet_id).first()

    if not sweet:
        raise HTTPException(
            status_code=404,
            detail="Sweet not found"
        )

    if sweet.quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Sweet out of stock"
        )

    sweet.quantity -= 1
    db.commit()
    db.refresh(sweet)

    return sweet

@app.post("/api/sweets/{sweet_id}/restock", response_model=SweetResponse)
def restock_sweet(
    sweet_id: int,
    payload: dict,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Admin check
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can restock sweets"
        )

    sweet = db.query(Sweet).filter(Sweet.id == sweet_id).first()

    if not sweet:
        raise HTTPException(
            status_code=404,
            detail="Sweet not found"
        )

    quantity = payload.get("quantity", 0)
    if quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid restock quantity"
        )

    sweet.quantity += quantity
    db.commit()
    db.refresh(sweet)

    return sweet

def seed_sweets():
    db = SessionLocal()

    
    sweets = [
        Sweet(name="Mysore Pak", category="Indian", price=30, quantity=15),
        Sweet(name="Gulab Jamun", category="Indian", price=20, quantity=25),
        Sweet(name="Rasgulla", category="Indian", price=18, quantity=20),
        Sweet(name="Kaju Katli", category="Indian", price=40, quantity=10),
        Sweet(name="Ladoo", category="Indian", price=15, quantity=30),
        ]
    db.add_all(sweets)
    db.commit()

    db.close()

@app.on_event("startup")
def startup_event():
    app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



create_tables()
# seed_sweets()
