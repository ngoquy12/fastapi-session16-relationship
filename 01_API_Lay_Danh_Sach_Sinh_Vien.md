# Kịch bản: API lấy danh sách sinh viên

Chào mừng các em đã quay trở lại với hệ thống Elearning của Rikkei Education, trong nội dung bài học này, chúng ta sẽ cùng nhau tìm hiểu về cách xây dựng API lấy danh sách sinh viên bằng FastAPI.

**[Giảng viên hướng mắt về phía camera, nét mặt nghiêm túc]**

Trong các hệ thống thực tế, khi hiển thị danh sách sinh viên, chúng ta không chỉ cần thông tin cá nhân của sinh viên mà còn cần biết sinh viên đó thuộc khoa nào. Đây chính là minh chứng rõ nét cho mối quan hệ Một - Nhiều giữa bảng Sinh viên và bảng Khoa mà chúng ta đã học: Một khoa có nhiều sinh viên, và mỗi sinh viên thuộc một khoa duy nhất. Để API trả về đầy đủ thông tin, chúng ta sẽ sử dụng kỹ thuật eager loading trong SQLAlchemy.

Bây giờ chúng ta cùng chuyển sang phần tiếp theo, đó là phân tích và viết code cho API này. Quy trình sẽ trải qua 3 bước: cập nhật Schema, viết logic ở Service, và định nghĩa Endpoint ở Router.

**Bước 1: Cập nhật Schema**
Mở file `app/schemas/student.py`. Chúng ta cần tạo một schema mới để định dạng dữ liệu trả về, bao gồm cả thông tin của Khoa.

**[Giảng viên chỉ tay vào dòng code Schema]**
```python
from pydantic import BaseModel
from typing import Optional

class DepartmentResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True

class StudentResponse(BaseModel):
    id: int
    full_name: str
    email: str
    department: Optional[DepartmentResponse]

    class Config:
        from_attributes = True
```

**Bước 2: Viết logic ở file Service**
Tiếp theo, mở file `app/services/student.py`. Chúng ta sử dụng `joinedload` để query dữ liệu từ cả 2 bảng cùng lúc, tối ưu hóa hiệu năng thay vì gặp lỗi N+1 query.

**[Giảng viên chỉ tay vào dòng code query]**
```python
from sqlalchemy.orm import Session, joinedload
from app.models.student import StudentModel

def get_all(db: Session):
    # Truy vấn tất cả sinh viên kèm theo thông tin khoa (quan hệ 1-N)
    return db.query(StudentModel).options(joinedload(StudentModel.department)).all()
```

**Bước 3: Định nghĩa Endpoint ở Router**
Cuối cùng, mở file `app/routers/student.py`, chúng ta sẽ gắn service này vào API lấy danh sách.

```python
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database import get_db
from app.services import student as student_service
from app.schemas.student import StudentResponse
from typing import List

@router.get("/students", response_model=List[StudentResponse], status_code=status.HTTP_200_OK)
def get_all_student(db: Session = Depends(get_db)):
    students = student_service.get_all(db)
    return students
```

**[Giảng viên thay đổi tông giọng, mang tính chất chia sẻ chuyên sâu]**

**Phần mở rộng: Tối ưu với Phân trang (Pagination)**
Nếu hệ thống của chúng ta có hàng chục ngàn sinh viên, việc trả về toàn bộ dữ liệu trong một API sẽ làm hệ thống chậm đi đáng kể. Các em nên áp dụng kỹ thuật Phân trang bằng `skip` và `limit` vào Service.

```python
def get_all_optimized(db: Session, skip: int = 0, limit: int = 100):
    return db.query(StudentModel).options(joinedload(StudentModel.department)).offset(skip).limit(limit).all()
```
Trên Router (Controller), chúng ta cập nhật lại endpoint để nhận tham số `skip` và `limit` từ Query parameters:

```python
@router.get("/students", response_model=List[StudentResponse], status_code=status.HTTP_200_OK)
def get_all_student(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    students = student_service.get_all_optimized(db, skip=skip, limit=limit)
    return students
```
Với thiết kế này, dữ liệu trả về sẽ luôn trong tầm kiểm soát, không làm quá tải hệ thống.

Tóm lại, thông qua API lấy danh sách sinh viên, chúng ta đã hiểu cách kết hợp dữ liệu giữa hai bảng có quan hệ Một - Nhiều để trả về một JSON hoàn chỉnh cho client. 

Cảm ơn các em đã theo dõi, hẹn gặp lại trong các bài học tiếp theo.
