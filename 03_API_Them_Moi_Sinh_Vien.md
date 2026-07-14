# Kịch bản: API thêm mới sinh viên

Chào mừng các em đã quay trở lại với hệ thống Elearning của Rikkei Education, trong nội dung bài học này, chúng ta sẽ cùng nhau tìm hiểu về thao tác quan trọng nhất: API thêm mới sinh viên.

**[Giảng viên hướng mắt về phía camera, nét mặt nghiêm túc]**

Khi thêm một sinh viên mới, chúng ta cần lưu ý hai điều kiện tiên quyết. Thứ nhất, hệ thống cần kiểm tra xem email của sinh viên đã được đăng ký hay chưa, để tránh trùng lặp dữ liệu. Thứ hai, sinh viên đó đăng ký vào khoa nào. Vì tồn tại mối quan hệ Một - Nhiều với bảng Khoa, nguyên tắc tính toàn vẹn tham chiếu bắt buộc hệ thống phải kiểm tra xem mã khoa (`department_id`) mà người dùng nhập vào có thực sự tồn tại hay không. Nếu email đã tồn tại hoặc khoa không tồn tại, chúng ta phải từ chối thao tác thêm mới.

Bây giờ chúng ta cùng chuyển sang phần tiếp theo, đó là triển khai luồng thêm mới gồm 3 bước: Định nghĩa Schema, xử lý Service và thiết lập Router.

**Bước 1: Cập nhật Schema tạo mới**
Mở file `app/schemas/student.py`. Chúng ta cần bổ sung trường `department_id` cho DTO nhận dữ liệu.

**[Giảng viên chỉ tay vào dòng code department_id]**
```python
from pydantic import BaseModel

class StudentCreate(BaseModel):
    full_name: str
    email: str
    department_id: int
```
Lưu ý, chúng ta không cần truyền `id` sinh viên vì cơ sở dữ liệu sẽ tự động tăng (autoincrement).

**Bước 2: Viết logic ở file Service**
Mở file `app/services/student.py`. Hàm `create_student` sẽ cần tham chiếu tới cả bảng Department để kiểm tra tính hợp lệ.

```python
from sqlalchemy.orm import Session
from app.models.student import StudentModel, DepartmentModel
from app.schemas.student import StudentCreate

def create_student(db: Session, student_data: StudentCreate):
    # 1. Kiểm tra email đã tồn tại hay chưa
    existing_student = db.query(StudentModel).filter(StudentModel.email == student_data.email).first()
    if existing_student:
        return "EMAIL_EXISTS"

    # 2. Kiểm tra xem khoa có tồn tại hay không
    department = db.query(DepartmentModel).filter(DepartmentModel.id == student_data.department_id).first()
    if not department:
        return "DEPARTMENT_NOT_FOUND"
        
    # Tạo đối tượng Sinh viên mới
    new_student = StudentModel(
        full_name=student_data.full_name,
        email=student_data.email,
        department_id=student_data.department_id
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student
```

**Bước 3: Định nghĩa Endpoint ở Router**
Mở file `app/routers/student.py` để sử dụng hàm Service vừa viết.

**[Giảng viên chỉ tay vào khối kiểm tra lỗi 400]**
```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from app.services import student as student_service
from app.schemas.student import StudentCreate, StudentResponse

@router.post("/students", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student_func(student: StudentCreate, db: Session = Depends(get_db)):
    result = student_service.create_student(db, student)
    
    if result == "EMAIL_EXISTS":
        raise HTTPException(status_code=400, detail="Email này đã được sử dụng")
    elif result == "DEPARTMENT_NOT_FOUND":
        raise HTTPException(status_code=400, detail="Mã khoa không tồn tại. Ràng buộc khóa ngoại bị vi phạm.")
        
    return result
```

Tóm lại, khi thực hiện thêm dữ liệu trong cơ sở dữ liệu có quan hệ, việc kiểm soát khóa ngoại và xác thực dữ liệu đầu vào là điều kiện tiên quyết để giữ cho dữ liệu không bị rác và không vi phạm tính toàn vẹn.

Cảm ơn các em đã theo dõi, hẹn gặp lại trong các bài học tiếp theo.
