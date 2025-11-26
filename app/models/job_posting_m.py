from click import DateTime
from sqlalchemy import Column, Integer, String, Date, ForeignKey, Enum, func
from sqlalchemy.orm import relationship
from app.database import Base
from enum import Enum as PyEnum


class ApprovalStatus(str, PyEnum):
    pending = "pending"
    accepted = "accepted"
    rejected = "rejected"


class JobPosting(Base):
    __tablename__ = "job_postings"

    id = Column(Integer, primary_key=True, index=True)
    job_description_id = Column(Integer, ForeignKey("job_descriptions.id"), nullable=False)
    number_of_positions = Column(Integer, nullable=False)
    employment_type = Column(String(50), nullable=False)
    location = Column(String(100), nullable=False)
    salary = Column(Integer)
    posting_date = Column(Date, nullable=False)
    closing_date = Column(Date)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    approval_status = Column(Enum(ApprovalStatus),default=ApprovalStatus.pending,nullable=False)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),server_onupdate=func.now(), nullable=False)

    # ---------------- Relationships ----------------
    job_description = relationship("JobDescription", back_populates="job_postings")
    created_by = relationship("User", back_populates="job_postings")
    candidates = relationship("Candidate", back_populates="job_posting")
