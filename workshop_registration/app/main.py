from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .database import Base, engine
from .routers import students, workshops, registrations

# Tự động tạo bảng nếu chưa tồn tại (dùng cho môi trường học tập/demo).
# Với dự án thực tế nên dùng Alembic để migrate.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Workshop Registration System",
    description="Hệ thống quản lý đăng ký workshop cho sinh viên",
    version="1.0.0",
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Trả về thông báo lỗi rõ ràng, không để hệ thống crash khi dữ liệu sai."""
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Dữ liệu gửi lên không hợp lệ.",
            "errors": exc.errors(),
        },
    )


app.include_router(students.router)
app.include_router(workshops.router)
app.include_router(registrations.router)


@app.get("/")
def root():
    return {"message": "Workshop Registration API is running."}
