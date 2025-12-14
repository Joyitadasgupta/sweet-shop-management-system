from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Sweet
from auth_dependencies import admin_required

router = APIRouter(
    prefix="/api/admin",
    tags=["Admin"]
)

# ➕ ADD SWEET
@router.post("/sweets")
def add_sweet(
    name: str,
    category: str,
    price: int,
    quantity: int,
    db: Session = Depends(get_db),
    admin = Depends(admin_required)
):
    sweet = Sweet(
        name=name,
        category=category,
        price=price,
        quantity=quantity
    )
    db.add(sweet)
    db.commit()
    db.refresh(sweet)
    return {"message": "Sweet added successfully", "sweet": sweet}


# ✏️ UPDATE SWEET
@router.put("/sweets/{sweet_id}")
def update_sweet(
    sweet_id: int,
    price: int,
    quantity: int,
    db: Session = Depends(get_db),
    admin = Depends(admin_required)
):
    sweet = db.query(Sweet).filter(Sweet.id == sweet_id).first()
    if not sweet:
        raise HTTPException(status_code=404, detail="Sweet not found")

    sweet.price = price
    sweet.quantity = quantity
    db.commit()
    return {"message": "Sweet updated successfully"}


# 🗑️ DELETE SWEET
@router.delete("/sweets/{sweet_id}")
def delete_sweet(
    sweet_id: int,
    db: Session = Depends(get_db),
    admin = Depends(admin_required)
):
    sweet = db.query(Sweet).filter(Sweet.id == sweet_id).first()
    if not sweet:
        raise HTTPException(status_code=404, detail="Sweet not found")

    db.delete(sweet)
    db.commit()
    return {"message": "Sweet deleted successfully"}
