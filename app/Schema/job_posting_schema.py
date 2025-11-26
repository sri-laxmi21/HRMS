from pydantic import BaseModel
from typing import Optional, List
from datetime import date


# ---------------- Candidate Output ----------------
class CandidateOut(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: str
    phone_number: str
    applied_date: date
    status: str

    class Config:
        from_attributes = True


# ---------------- Base ----------------
class JobPostingBase(BaseModel):
    job_role_id: int
    number_of_positions: int
    employment_type: str
    location: str
    salary: Optional[int]
    posting_date: date
    closing_date: Optional[date]


# ---------------- Create Schema ----------------
class JobPostingCreate(JobPostingBase):
    pass


# ---------------- Update Schema ----------------
class JobPostingUpdate(BaseModel):
    job_role_id: Optional[int]
    number_of_positions: Optional[int]
    employment_type: Optional[str]
    location: Optional[str]
    salary: Optional[int]
    posting_date: Optional[date]
    closing_date: Optional[date]
    approval_status: Optional[str]


# ---------------- Output ----------------
class JobPostingOut(JobPostingBase):
    id: int
    created_by_id: int
    approval_status: str

    candidates: Optional[List[CandidateOut]]

    class Config:
        from_attributes = True
