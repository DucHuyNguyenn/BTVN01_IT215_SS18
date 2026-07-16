"""
Định nghĩa các bảng dữ liệu: Student, Workshop, Registration.

Quan hệ: Student (1) --- (N) Registration (N) --- (1) Workshop
=> Student và Workshop có quan hệ N-N thông qua bảng trung gian Registration.
"""
import enum

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .database import Base


class StudentStatus(str, enum.Enum):
    active = "active"        # đang học, được phép đăng ký
    inactive = "inactive"    # ngừng hoạt động, không được phép đăng ký


class WorkshopStatus(str, enum.Enum):
    open = "open"            # đang mở đăng ký
    closed = "closed"        # đã đóng đăng ký (đủ người hoặc hết hạn)
    cancelled = "cancelled"  # workshop bị hủy


class RegistrationStatus(str, enum.Enum):
    registered = "registered"  # đang đăng ký hợp lệ
    cancelled = "cancelled"    # sinh viên đã hủy đăng ký


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    student_code = Column(String(20), unique=True, nullable=False, index=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    status = Column(Enum(StudentStatus), default=StudentStatus.active, nullable=False)

    registrations = relationship(
        "Registration", back_populates="student", cascade="all, delete-orphan"
    )


class Workshop(Base):
    __tablename__ = "workshops"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(String(1000), nullable=True)
    maximum_participants = Column(Integer, nullable=False)
    status = Column(Enum(WorkshopStatus), default=WorkshopStatus.open, nullable=False)
    start_time = Column(DateTime, nullable=False)

    registrations = relationship(
        "Registration", back_populates="workshop", cascade="all, delete-orphan"
    )


class Registration(Base):
    """
    Bảng trung gian thể hiện quan hệ N-N giữa Student và Workshop.

    Lưu ý thiết kế: KHÔNG đặt UNIQUE(student_id, workshop_id) ở tầng DB,
    vì khi sinh viên hủy đăng ký thì bản ghi được GIỮ LẠI (đổi status = cancelled)
    thay vì xóa, để còn lịch sử. Việc chống đăng ký trùng được kiểm tra ở tầng
    service: chỉ chặn khi đã tồn tại một bản ghi có status = registered.
    """

    __tablename__ = "registrations"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    workshop_id = Column(Integer, ForeignKey("workshops.id"), nullable=False, index=True)
    registered_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(
        Enum(RegistrationStatus), default=RegistrationStatus.registered, nullable=False
    )

    student = relationship("Student", back_populates="registrations")
    workshop = relationship("Workshop", back_populates="registrations")
