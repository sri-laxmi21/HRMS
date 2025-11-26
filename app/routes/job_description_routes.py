from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app.models.job_description_m import JobDescription
from app.schema.job_description_schema import (
    JobDescriptionCreate,
    JobDescriptionOut,
    JobDescriptionUpdate
)

router = APIRouter(
    prefix="/job-descriptions",
    tags=["Job Descriptions"]
)

# ---------------- CREATE ----------------
@router.post("/", response_model=JobDescriptionOut)
def create_job_description(payload: JobDescriptionCreate, db: Session = Depends(get_db)):
    new_desc = JobDescription(**payload.dict())
    db.add(new_desc)
    db.commit()
    db.refresh(new_desc)
    return JobDescriptionOut.from_orm(new_desc)


# ---------------- GET ALL ----------------
@router.get("/", response_model=List[JobDescriptionOut])
def get_all_job_descriptions(db: Session = Depends(get_db)):
    descriptions = db.query(JobDescription).all()
    return [JobDescriptionOut.from_orm(d) for d in descriptions]


# ---------------- GET BY ID ----------------
@router.get("/{desc_id}", response_model=JobDescriptionOut)
def get_job_description(desc_id: int, db: Session = Depends(get_db)):
    desc = db.query(JobDescription).filter(JobDescription.id == desc_id).first()
    if not desc:
        raise HTTPException(status_code=404, detail="Job description not found")
    return JobDescriptionOut.from_orm(desc)


# ---------------- UPDATE ----------------
@router.put("/{desc_id}", response_model=JobDescriptionOut)
def update_job_description(desc_id: int, payload: JobDescriptionUpdate, db: Session = Depends(get_db)):
    db_desc = db.query(JobDescription).filter(JobDescription.id == desc_id).first()
    if not db_desc:
        raise HTTPException(status_code=404, detail="Job description not found")

    for key, value in payload.dict(exclude_unset=True).items():
        setattr(db_desc, key, value)

    db_desc.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_desc)
    return JobDescriptionOut.from_orm(db_desc)


# ---------------- DELETE ----------------
@router.delete("/{desc_id}")
def delete_job_description(desc_id: int, db: Session = Depends(get_db)):
    db_desc = db.query(JobDescription).filter(JobDescription.id == desc_id).first()
    if not db_desc:
        raise HTTPException(status_code=404, detail="Job description not found")

    db.delete(db_desc)
    db.commit()
    return {"detail": "Job description deleted successfully"}
