"""
Nghiệp vụ liên quan tới workshop.
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from .. import models, schemas


def create_workshop(db: Session, data: schemas.WorkshopCreate) -> models.Workshop:
    workshop = models.Workshop(
        title=data.title,
        description=data.description,
        maximum_participants=data.maximum_participants,
        status=data.status,
        start_time=data.start_time,
    )
    db.add(workshop)
    db.commit()
    db.refresh(workshop)
    return workshop


def get_workshops(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Workshop).offset(skip).limit(limit).all()


def get_workshop_or_404(db: Session, workshop_id: int) -> models.Workshop:
    workshop = db.query(models.Workshop).filter(models.Workshop.id == workshop_id).first()
    if not workshop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy workshop với id={workshop_id}.",
        )
    return workshop


def count_active_registrations(db: Session, workshop_id: int) -> int:
    return (
        db.query(models.Registration)
        .filter(
            models.Registration.workshop_id == workshop_id,
            models.Registration.status == models.RegistrationStatus.registered,
        )
        .count()
    )


def get_workshop_detail(db: Session, workshop_id: int) -> dict:
    workshop = get_workshop_or_404(db, workshop_id)
    current = count_active_registrations(db, workshop_id)
    return {
        "id": workshop.id,
        "title": workshop.title,
        "description": workshop.description,
        "maximum_participants": workshop.maximum_participants,
        "status": workshop.status,
        "start_time": workshop.start_time,
        "current_participants": current,
    }
