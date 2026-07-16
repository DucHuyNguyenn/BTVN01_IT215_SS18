from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import schemas
from ..database import get_db
from ..services import registration_service

router = APIRouter(prefix="/registrations", tags=["Registrations"])


@router.post("", response_model=schemas.RegistrationResponse, status_code=201)
def register_workshop(data: schemas.RegistrationCreate, db: Session = Depends(get_db)):
    """Đăng ký một sinh viên vào một workshop (kiểm tra đầy đủ các ràng buộc)."""
    return registration_service.register_workshop(db, data)


@router.put("/{registration_id}", response_model=schemas.RegistrationResponse)
def cancel_registration(registration_id: int, db: Session = Depends(get_db)):
    """Hủy đăng ký (đổi status -> cancelled, không xóa dữ liệu để giữ lịch sử)."""
    return registration_service.cancel_registration(db, registration_id)
