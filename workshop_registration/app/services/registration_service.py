"""
Nghiệp vụ liên quan tới đăng ký workshop.

Đây là phần lõi quan trọng nhất của hệ thống, xử lý toàn bộ các ràng buộc:
- Sinh viên / workshop phải tồn tại.
- Sinh viên phải đang active.
- Workshop phải đang open và chưa bắt đầu.
- Không đăng ký trùng (khi đang ở trạng thái registered).
- Không vượt quá số lượng tối đa.
"""
from datetime import datetime

from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from .. import models, schemas
from .student_service import get_student_or_404
from .workshop_service import get_workshop_or_404, count_active_registrations


def register_workshop(db: Session, data: schemas.RegistrationCreate) -> models.Registration:
    student = get_student_or_404(db, data.student_id)
    workshop = get_workshop_or_404(db, data.workshop_id)

    if student.status != models.StudentStatus.active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sinh viên không còn hoạt động (inactive), không thể đăng ký workshop.",
        )

    if workshop.status != models.WorkshopStatus.open:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workshop hiện không mở đăng ký (đã đóng hoặc đã bị hủy).",
        )

    if workshop.start_time <= datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workshop đã bắt đầu hoặc đã diễn ra, không thể đăng ký.",
        )

    existing_active = (
        db.query(models.Registration)
        .filter(
            models.Registration.student_id == data.student_id,
            models.Registration.workshop_id == data.workshop_id,
            models.Registration.status == models.RegistrationStatus.registered,
        )
        .first()
    )
    if existing_active:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Sinh viên đã đăng ký workshop này rồi, không thể đăng ký trùng.",
        )

    current_count = count_active_registrations(db, data.workshop_id)
    if current_count >= workshop.maximum_participants:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workshop đã đủ số lượng người đăng ký tối đa.",
        )

    # Nếu sinh viên từng hủy đăng ký workshop này trước đó, tái sử dụng bản ghi cũ
    # thay vì tạo bản ghi mới, để giữ lịch sử gọn gàng.
    old_registration = (
        db.query(models.Registration)
        .filter(
            models.Registration.student_id == data.student_id,
            models.Registration.workshop_id == data.workshop_id,
            models.Registration.status == models.RegistrationStatus.cancelled,
        )
        .first()
    )

    if old_registration:
        old_registration.status = models.RegistrationStatus.registered
        old_registration.registered_at = datetime.utcnow()
        registration = old_registration
    else:
        registration = models.Registration(
            student_id=data.student_id,
            workshop_id=data.workshop_id,
            status=models.RegistrationStatus.registered,
        )
        db.add(registration)

    db.commit()
    db.refresh(registration)
    return registration


def cancel_registration(db: Session, registration_id: int) -> models.Registration:
    registration = (
        db.query(models.Registration)
        .filter(models.Registration.id == registration_id)
        .first()
    )
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy đăng ký với id={registration_id}.",
        )
    if registration.status == models.RegistrationStatus.cancelled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Đăng ký này đã được hủy trước đó.",
        )

    registration.status = models.RegistrationStatus.cancelled
    db.commit()
    db.refresh(registration)
    return registration


def get_student_workshops(db: Session, student_id: int):
    get_student_or_404(db, student_id)
    return (
        db.query(models.Registration)
        .filter(models.Registration.student_id == student_id)
        .all()
    )


def get_workshop_students(db: Session, workshop_id: int):
    get_workshop_or_404(db, workshop_id)
    return (
        db.query(models.Registration)
        .filter(models.Registration.workshop_id == workshop_id)
        .all()
    )
