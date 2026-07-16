"""
Pydantic schemas dùng để validate dữ liệu đầu vào/đầu ra của API.
"""
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr, ConfigDict, Field


class StudentStatus(str, Enum):
    active = "active"
    inactive = "inactive"


class WorkshopStatus(str, Enum):
    open = "open"
    closed = "closed"
    cancelled = "cancelled"


class RegistrationStatus(str, Enum):
    registered = "registered"
    cancelled = "cancelled"


# ---------------------- Student ----------------------
class StudentCreate(BaseModel):
    student_code: str = Field(..., min_length=1, max_length=20)
    full_name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    status: StudentStatus = StudentStatus.active


class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_code: str
    full_name: str
    email: EmailStr
    status: StudentStatus


# ---------------------- Workshop ----------------------
class WorkshopCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    maximum_participants: int = Field(..., gt=0)
    start_time: datetime
    status: WorkshopStatus = WorkshopStatus.open


class WorkshopResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str] = None
    maximum_participants: int
    status: WorkshopStatus
    start_time: datetime


class WorkshopDetailResponse(WorkshopResponse):
    """Dữ liệu chi tiết workshop, có thêm số lượng người đã đăng ký hiện tại."""
    current_participants: int


# ---------------------- Registration ----------------------
class RegistrationCreate(BaseModel):
    student_id: int
    workshop_id: int


class RegistrationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_id: int
    workshop_id: int
    registered_at: datetime
    status: RegistrationStatus


class StudentWorkshopItem(BaseModel):
    """Dữ liệu lồng nhau: 1 workshop mà sinh viên đã đăng ký, kèm trạng thái đăng ký."""
    model_config = ConfigDict(from_attributes=True)

    registration_id: int
    registration_status: RegistrationStatus
    registered_at: datetime
    workshop: WorkshopResponse


class WorkshopStudentItem(BaseModel):
    """Dữ liệu lồng nhau: 1 sinh viên đã đăng ký workshop, kèm trạng thái đăng ký."""
    model_config = ConfigDict(from_attributes=True)

    registration_id: int
    registration_status: RegistrationStatus
    registered_at: datetime
    student: StudentResponse
