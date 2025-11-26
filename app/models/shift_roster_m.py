from sqlalchemy import Column, DateTime, Integer, String, Boolean, func
from sqlalchemy.orm import relationship
from app.database import Base

class ShiftRoster(Base):
    __tablename__ = "shift_rosters"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    is_active = Column(Boolean, default=True)

    # Relations
    shift_roster_details = relationship("ShiftRosterDetail", back_populates="shift_roster")
    user_shifts = relationship("UserShift", back_populates="shift_roster")

    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),server_onupdate=func.now(), nullable=False)