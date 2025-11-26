from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.shift_roster_detail_m import ShiftRosterDetail
from app.schema.shift_roster_detail_schema import (
    ShiftRosterDetailCreate,
    ShiftRosterDetailUpdate,
    ShiftRosterDetailOut,
)

router = APIRouter(prefix="/shift-roster-details", tags=["Shift Roster Details"])


# ---------- SERIALIZER ----------
def serialize(data: ShiftRosterDetail):
    return {
        "id": data.id,
        "shift_roster_id": data.shift_roster_id,
        "week_day_id": data.week_day_id,
        "shift_id": data.shift_id,
        "created_at": data.created_at,
        "updated_at": data.updated_at,
    }


# ---------- CREATE ----------
@router.post("/", response_model=ShiftRosterDetailOut)
def create_detail(payload: ShiftRosterDetailCreate, db: Session = Depends(get_db)):
    detail = ShiftRosterDetail(**payload.dict())
    db.add(detail)
    db.commit()
    db.refresh(detail)
    return serialize(detail)


# ---------- GET ALL ----------
@router.get("/", response_model=List[ShiftRosterDetailOut])
def get_all_details(db: Session = Depends(get_db)):
    details = db.query(ShiftRosterDetail).all()
    return [serialize(d) for d in details]


# ---------- GET ONE ----------
@router.get("/{detail_id}", response_model=ShiftRosterDetailOut)
def get_detail(detail_id: int, db: Session = Depends(get_db)):
    detail = db.query(ShiftRosterDetail).filter(ShiftRosterDetail.id == detail_id).first()
    if not detail:
        raise HTTPException(status_code=404, detail="Shift Roster Detail not found")
    return serialize(detail)


# ---------- UPDATE ----------
@router.put("/{detail_id}", response_model=ShiftRosterDetailOut)
def update_detail(
    detail_id: int,
    update_data: ShiftRosterDetailUpdate,
    db: Session = Depends(get_db)
):

    detail = db.query(ShiftRosterDetail).filter(ShiftRosterDetail.id == detail_id).first()
    if not detail:
        raise HTTPException(status_code=404, detail="Shift Roster Detail not found")

    for key, value in update_data.dict(exclude_unset=True).items():
        setattr(detail, key, value)

    db.commit()
    db.refresh(detail)
    return serialize(detail)


# ---------- DELETE ----------
@router.delete("/{detail_id}")
def delete_detail(detail_id: int, db: Session = Depends(get_db)):
    detail = db.query(ShiftRosterDetail).filter(ShiftRosterDetail.id == detail_id).first()
    if not detail:
        raise HTTPException(status_code=404, detail="Shift Roster Detail not found")

    db.delete(detail)
    db.commit()

    return {"message": "Shift Roster Detail deleted successfully"}
