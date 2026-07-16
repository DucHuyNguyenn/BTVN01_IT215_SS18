from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import schemas
from ..database import get_db
from ..services import workshop_service, registration_service

router = APIRouter(prefix="/workshops", tags=["Workshops"])


@router.post("", response_model=schemas.WorkshopResponse, status_code=201)
def create_workshop(data: schemas.WorkshopCreate, db: Session = Depends(get_db)):
    return workshop_service.create_workshop(db, data)


@router.get("", response_model=List[schemas.WorkshopResponse])
def list_workshops(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return workshop_service.get_workshops(db, skip, limit)


@router.get("/{workshop_id}", response_model=schemas.WorkshopDetailResponse)
def get_workshop(workshop_id: int, db: Session = Depends(get_db)):
    return workshop_service.get_workshop_detail(db, workshop_id)


@router.get("/{workshop_id}/students", response_model=List[schemas.WorkshopStudentItem])
def get_workshop_students(workshop_id: int, db: Session = Depends(get_db)):
    """Lấy danh sách sinh viên đã đăng ký một workshop (kèm trạng thái)."""
    registrations = registration_service.get_workshop_students(db, workshop_id)
    return [
        schemas.WorkshopStudentItem(
            registration_id=r.id,
            registration_status=r.status,
            registered_at=r.registered_at,
            student=r.student,
        )
        for r in registrations
    ]
