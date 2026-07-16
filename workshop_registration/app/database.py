"""
Cấu hình kết nối cơ sở dữ liệu (MySQL) bằng SQLAlchemy.
"""
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

load_dotenv()

# Ví dụ: mysql+pymysql://user:password@host:3306/ten_database
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:password@localhost:3306/workshop_db",
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependency cung cấp session DB cho mỗi request, tự đóng sau khi dùng xong."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
