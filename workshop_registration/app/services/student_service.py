"""
Nghiệp vụ liên quan tới sinh viên.
"""
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from .. import models, schemas


def create_student(db: Session, data: schemas.StudentCreate) -> models.Student:
    existing = (
        db.query(models.Student)
        .filter(
            (models.Student.student_code == data.student_code)
            | (models.Student.email == data.email)
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Mã sinh viên hoặc email đã tồn tại trong hệ thống.",
        )

    student = models.Student(
        student_code=data.student_code,
        full_name=data.full_name,
        email=data.email,
        status=data.status,
    )
    db.add(student)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Mã sinh viên hoặc email đã tồn tại trong hệ thống.",
        )
    db.refresh(student)
    return student


def get_students(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Student).offset(skip).limit(limit).all()


def get_student_or_404(db: Session, student_id: int) -> models.Student:
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy sinh viên với id={student_id}.",
        )
    return student
