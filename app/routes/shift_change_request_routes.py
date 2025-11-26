from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.shift_change_request_m import ShiftChangeRequest, RequestStatus
from app.models.user_shifts_m import UserShift
from app.models.shift_m import Shift

from app.schema.shift_change_request_schema import (
    ShiftChangeRequestCreate,
    ShiftChangeRequestUpdate,
    ShiftChangeRequestOut
)

router = APIRouter(prefix="/shift-change-requests", tags=["Shift Change Requests"])


# ---------------------- SERIALIZER ----------------------
def serialize_shift_request(req: ShiftChangeRequest):
    return {
        "id": req.id,
        "user_id": req.user_id,
        "old_shift_id": req.old_shift_id,
        "new_shift_id": req.new_shift_id,
        "request_date": req.request_date,
        "reason": req.reason,
        "status": req.status.value if hasattr(req.status, "value") else req.status,
    }


# ---------------------- CREATE ----------------------
@router.post("/", response_model=ShiftChangeRequestOut)
def create_request(request_data: ShiftChangeRequestCreate, db: Session = Depends(get_db)):

    req = ShiftChangeRequest(**request_data.dict())
    db.add(req)
    db.commit()
    db.refresh(req)

    return serialize_shift_request(req)


# ---------------------- GET ALL ----------------------
@router.get("/", response_model=List[ShiftChangeRequestOut])
def get_all_requests(db: Session = Depends(get_db)):
    items = db.query(ShiftChangeRequest).all()
    return [serialize_shift_request(i) for i in items]


# ---------------------- GET BY ID ----------------------
@router.get("/{request_id}", response_model=ShiftChangeRequestOut)
def get_request(request_id: int, db: Session = Depends(get_db)):

    req = db.query(ShiftChangeRequest).filter(ShiftChangeRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")

    return serialize_shift_request(req)


# ---------------------- UPDATE ----------------------
@router.put("/{request_id}", response_model=ShiftChangeRequestOut)
def update_request(request_id: int, update_data: ShiftChangeRequestUpdate, db: Session = Depends(get_db)):

    req = db.query(ShiftChangeRequest).filter(ShiftChangeRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")

    for key, value in update_data.dict(exclude_unset=True).items():
        setattr(req, key, value)

    db.commit()
    db.refresh(req)

    return serialize_shift_request(req)


# ---------------------- DELETE ----------------------
@router.delete("/{request_id}")
def delete_request(request_id: int, db: Session = Depends(get_db)):

    req = db.query(ShiftChangeRequest).filter(ShiftChangeRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")

    db.delete(req)
    db.commit()

    return {"message": "Request deleted successfully"}


# -------------------------------------------------------
#          APPROVE / REJECT SHIFT CHANGE REQUEST
# -------------------------------------------------------
@router.put("/{request_id}/approve", response_model=ShiftChangeRequestOut)
def approve_shift_change(request_id: int, payload: ShiftChangeRequestUpdate, db: Session = Depends(get_db)):

    req = db.query(ShiftChangeRequest).filter(ShiftChangeRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Shift change request not found")

    # Already approved
    if req.status == RequestStatus.Approved:
        raise HTTPException(status_code=400, detail="Request already approved")

    # New shift must exist
    new_shift = db.query(Shift).filter(Shift.id == req.new_shift_id).first()
    if not new_shift:
        raise HTTPException(status_code=404, detail="New shift not found")

    # Reject logic
    if payload.status == RequestStatus.Rejected:
        req.status = RequestStatus.Rejected
        db.commit()
        db.refresh(req)
        return serialize_shift_request(req)

    # Approve logic
    if payload.status == RequestStatus.Approved:

        # Deactivate current active shift
        active_shift = (
            db.query(UserShift)
            .filter(UserShift.user_id == req.user_id, UserShift.is_active == True)
            .first()
        )

        if active_shift:
            active_shift.is_active = False

        # Assign new shift
        new_user_shift = UserShift(
            user_id=req.user_id,
            shift_id=req.new_shift_id,
            shift_roster_id=active_shift.shift_roster_id if active_shift else None,
            assigned_date=req.request_date,
            is_active=True,
        )

        db.add(new_user_shift)

        # Update request status
        req.status = RequestStatus.Approved
        db.commit()
        db.refresh(req)

        return serialize_shift_request(req)

    raise HTTPException(status_code=400, detail="Invalid status")
