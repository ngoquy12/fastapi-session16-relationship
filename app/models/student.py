# Thiết lập model cho students
from database import Base
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship


class DepartmentModel(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True)
    name = Column(String(100))

    # Một khoa có mối quan hệ với nhiều sinh viên
    students = relationship("StudentModel", back_populates="department")


# Bước 1: Khai báo các model chính
class StudentModel(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True)

    # Tạo khóa ngoại được cấu hình ở bảng con
    department_id = Column(Integer, ForeignKey("departments.id"))

    # 1 sinh viên chỉ thuộc về 1 khoa duy nhất
    department = relationship("DepartmentModel", back_populates="students")
