from click import DateTime
from sqlalchemy import Column, Integer, Date, Boolean, ForeignKey, func
from sqlalchemy.orm import relationship
from app.database import Base

class UserShift(Base):
    __tablename__ = "user_shifts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    shift_id = Column(Integer, ForeignKey("shifts.id"), nullable=False)
    shift_roster_id = Column(Integer, ForeignKey("shift_rosters.id", ondelete="CASCADE"), nullable=False)

    assigned_date = Column(Date, nullable=False)
    is_active = Column(Boolean, default=True)

    # Relations
    user = relationship("User", back_populates="user_shifts")
    shift = relationship("Shift", back_populates="user_shifts")
    shift_roster = relationship("ShiftRoster", back_populates="user_shifts")


    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),server_onupdate=func.now(), nullable=False)