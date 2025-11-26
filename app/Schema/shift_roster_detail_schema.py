from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# ---------- BASE ----------
class ShiftRosterDetailBase(BaseModel):
    shift_roster_id: int
    week_day_id: int
    shift_id: int


# ---------- CREATE ----------
class ShiftRosterDetailCreate(ShiftRosterDetailBase):
    pass


# ---------- UPDATE ----------
class ShiftRosterDetailUpdate(BaseModel):
    shift_roster_id: Optional[int] = None
    week_day_id: Optional[int] = None
    shift_id: Optional[int] = None


# ---------- OUTPUT ----------
class ShiftRosterDetailOut(ShiftRosterDetailBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
