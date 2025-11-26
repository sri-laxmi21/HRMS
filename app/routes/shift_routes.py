from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.shift_m import Shift
from app.models.user_m import User
from app.models.user_shifts_m import UserShift
from app.schema.shift_schema import ShiftCreate, ShiftUpdate, ShiftOut
from app.schema.user_schema import UserOut
from app.dependencies import require_manager, require_admin

router = APIRouter(prefix="/shifts", tags=["Shifts"])


# ➕ CREATE SHIFT (Manager Only)
@router.post("/", response_model=ShiftOut)
def create_shift(
    shift_in: ShiftCreate,
    db: Session = Depends(get_db),
    manager = Depends(require_manager)
):
    existing = db.query(Shift).filter(
        (Shift.shift_name == shift_in.shift_name) |
        (Shift.shift_code == shift_in.shift_code)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Shift already exists")

    new_shift = Shift(
        **shift_in.dict(),
        created_by=manager.id
    )

    db.add(new_shift)
    db.commit()
    db.refresh(new_shift)
    return new_shift


# 📋 GET ALL SHIFTS (Public)
@router.get("/", response_model=List[ShiftOut])
def get_all_shifts(db: Session = Depends(get_db)):
    return db.query(Shift).all()


# 🔍 GET SHIFT BY ID (Public)
@router.get("/{shift_id}", response_model=ShiftOut)
def get_shift(shift_id: int, db: Session = Depends(get_db)):
    shift = db.query(Shift).filter(Shift.id == shift_id).first()
    if not shift:
        raise HTTPException(status_code=404, detail="Shift not found")
    return shift


# ✏️ UPDATE SHIFT (Manager Only)
@router.put("/{shift_id}", response_model=ShiftOut)
def update_shift(
    shift_id: int,
    updated_data: ShiftUpdate,
    db: Session = Depends(get_db),
    manager = Depends(require_manager)
):
    shift = db.query(Shift).filter(Shift.id == shift_id).first()
    if not shift:
        raise HTTPException(status_code=404, detail="Shift not found")

    for key, value in updated_data.dict(exclude_unset=True).items():
        setattr(shift, key, value)

    db.commit()
    db.refresh(shift)
    return shift


# ❌ DELETE SHIFT (Manager Only)
@router.delete("/{shift_id}")
def delete_shift(
    shift_id: int,
    db: Session = Depends(get_db),
    manager = Depends(require_manager)
):
    shift = db.query(Shift).filter(Shift.id == shift_id).first()
    if not shift:
        raise HTTPException(status_code=404, detail="Shift not found")

    db.delete(shift)
    db.commit()
    return {"message": "Shift deleted successfully"}


# 📊 👉 ADMIN DASHBOARD  
# Get ALL users working under a specific manager in a specific shift
@router.get("/{manager_id}/{shift_id}/users", response_model=List[UserOut])
def get_users_under_manager_and_shift(
    manager_id: int,
    shift_id: int,
    db: Session = Depends(get_db),
    admin = Depends(require_admin)   # ONLY ADMIN CAN ACCESS THIS
):
    users = (
        db.query(User)
        .join(UserShift, User.id == UserShift.user_id)
        .filter(
            User.manager_id == manager_id,
            UserShift.shift_id == shift_id
        )
        .all()
    )

    if not users:
        raise HTTPException(
            status_code=404,
            detail="No users found for this manager in this shift"
        )

    return users
