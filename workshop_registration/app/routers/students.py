from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import schemas
from ..database import get_db
from ..services import student_service, registration_service

router = APIRouter(prefix="/students", tags=["Students"])


@router.post("", response_model=schemas.StudentResponse, status_code=201)
def create_student(data: schemas.StudentCreate, db: Session = Depends(get_db)):
    return student_service.create_student(db, data)


@router.get("", response_model=List[schemas.StudentResponse])
def list_students(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return student_service.get_students(db, skip, limit)


@router.get("/{student_id}", response_model=schemas.StudentResponse)
def get_student(student_id: int, db: Session = Depends(get_db)):
    return student_service.get_student_or_404(db, student_id)


@router.get("/{student_id}/workshops", response_model=List[schemas.StudentWorkshopItem])
def get_student_workshops(student_id: int, db: Session = Depends(get_db)):
    """Lấy danh sách workshop mà một sinh viên đã đăng ký (kèm trạng thái)."""
    registrations = registration_service.get_student_workshops(db, student_id)
    return [
        schemas.StudentWorkshopItem(
            registration_id=r.id,
            registration_status=r.status,
            registered_at=r.registered_at,
            workshop=r.workshop,
        )
        for r in registrations
    ]
