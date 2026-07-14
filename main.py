from fastapi import FastAPI
from database import Base, engine
from app.routers.student import router as student_router
import app.models.student

# Lệnh yêu cầu SQLAlchemy quét tất cả các Model đã import và tạo bảng tương ứng nếu chưa tồn tại
Base.metadata.create_all(bind=engine)

app = FastAPI()


# Đăng ký router cho student vào thống của fastapi
app.include_router(student_router)
