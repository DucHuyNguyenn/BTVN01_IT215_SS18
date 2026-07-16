# Workshop Registration System

Hệ thống API quản lý workshop và đăng ký workshop cho sinh viên, xây dựng bằng FastAPI + MySQL.

## 1. Cài đặt

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Cấu hình database

1. Tạo database MySQL:

```sql
CREATE DATABASE workshop_db CHARACTER SET utf8mb4;
```

2. Copy file `.env.example` thành `.env` và chỉnh sửa thông tin kết nối:

```bash
cp .env.example .env
```

```
DATABASE_URL=mysql+pymysql://<user>:<password>@<host>:3306/workshop_db
```

## 3. Chạy ứng dụng

```bash
uvicorn app.main:app --reload
```

Các bảng sẽ được tự động tạo khi ứng dụng khởi động (`Base.metadata.create_all`).

Truy cập Swagger UI để test API tại: http://127.0.0.1:8000/docs

## 4. Danh sách API

| Method | Endpoint | Chức năng |
|---|---|---|
| POST | /students | Tạo sinh viên |
| GET | /students | Lấy danh sách sinh viên |
| GET | /students/{id} | Lấy chi tiết sinh viên |
| GET | /students/{id}/workshops | Lấy danh sách workshop của 1 sinh viên |
| POST | /workshops | Tạo workshop |
| GET | /workshops | Lấy danh sách workshop |
| GET | /workshops/{id} | Lấy chi tiết workshop (kèm số người đã đăng ký) |
| GET | /workshops/{id}/students | Lấy danh sách sinh viên của 1 workshop |
| POST | /registrations | Đăng ký workshop |
| PUT | /registrations/{id} | Hủy đăng ký |

## 5. Cấu trúc thư mục

```
workshop_registration/
├── app/
│   ├── main.py                 # khởi tạo app, include router
│   ├── database.py             # kết nối MySQL, session
│   ├── models.py                # SQLAlchemy models (Student, Workshop, Registration)
│   ├── schemas.py                # Pydantic schemas (request/response)
│   ├── services/                 # xử lý nghiệp vụ (business logic)
│   │   ├── student_service.py
│   │   ├── workshop_service.py
│   │   └── registration_service.py
│   └── routers/                  # định nghĩa endpoint (API layer)
│       ├── students.py
│       ├── workshops.py
│       └── registrations.py
├── requirements.txt
├── .env.example
└── BAOCAO.md                      # báo cáo phân tích + thiết kế (Phần 1)
```

## 6. Test nhanh bằng curl

```bash
# Tạo sinh viên
curl -X POST http://127.0.0.1:8000/students \
  -H "Content-Type: application/json" \
  -d '{"student_code":"SV001","full_name":"Nguyen Van A","email":"a@example.com"}'

# Tạo workshop
curl -X POST http://127.0.0.1:8000/workshops \
  -H "Content-Type: application/json" \
  -d '{"title":"Ky nang viet CV","maximum_participants":2,"start_time":"2026-12-31T09:00:00"}'

# Đăng ký
curl -X POST http://127.0.0.1:8000/registrations \
  -H "Content-Type: application/json" \
  -d '{"student_id":1,"workshop_id":1}'

# Hủy đăng ký
curl -X PUT http://127.0.0.1:8000/registrations/1
```
