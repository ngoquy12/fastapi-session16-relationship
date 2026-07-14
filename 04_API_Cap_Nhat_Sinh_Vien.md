# Kịch bản: API cập nhật sinh viên

Chào mừng các em đã quay trở lại với hệ thống Elearning của Rikkei Education, trong nội dung bài học này, chúng ta sẽ kết thúc chuỗi API quản lý với bài toán cập nhật thông tin sinh viên.

**[Giảng viên hướng mắt về phía camera, nét mặt nghiêm túc]**

Thao tác cập nhật sinh viên cũng đòi hỏi tính chặt chẽ tương tự như khi thêm mới. Sinh viên có thể đổi tên, đổi email và thậm chí là xin chuyển khoa. Khi có sự thay đổi về khoa, cột khóa ngoại `department_id` của bản ghi sinh viên đó sẽ thay đổi, phá vỡ liên kết với khoa cũ và thiết lập quan hệ 1-N với khoa mới. Hệ thống bắt buộc phải kiểm tra xem mã khoa mới có tồn tại hay không. Đồng thời, chúng chi tiết cũng phải xác minh xem sinh viên cần cập nhật có thực sự tồn tại trong hệ thống hay không.

Bây giờ chúng ta cùng chuyển sang phần tiếp theo, đó là bắt tay vào thực hiện 3 bước tiêu chuẩn: Schema, Service, và Router.

**Bước 1: Cập nhật Schema**
Mở file `app/schemas/student.py` và điều chỉnh cấu trúc `StudenUpdatePut`. Chúng ta bổ sung `department_id` vào yêu cầu cập nhật.

```python
from pydantic import BaseModel

class StudenUpdatePut(BaseModel):
    full_name: str
    email: str
    department_id: int
```

**Bước 2: Viết logic ở file Service**
Mở file `app/services/student.py`. Hàm `put_student` sẽ thực hiện quy trình kiểm tra kép.

**[Giảng viên chỉ tay vào phần kiểm tra sinh viên và khoa]**
```python
from sqlalchemy.orm import Session
from app.models.student import StudentModel, DepartmentModel
from app.schemas.student import StudenUpdatePut

def put_student(db: Session, student_id: int, student_data: StudenUpdatePut):
    # 1. Lấy thông hiện tại sinh viên
    student = db.query(StudentModel).filter(StudentModel.id == student_id).first()
    if not student:
        return "STUDENT_NOT_FOUND"

    # 2. Kiểm tra mã khoa mới có hợp lệ không
    department = db.query(DepartmentModel).filter(DepartmentModel.id == student_data.department_id).first()
    if not department:
        return "DEPARTMENT_NOT_FOUND"

    # 3. Tiến hành cập nhật
    student.full_name = student_data.full_name
    student.email = student_data.email
    student.department_id = student_data.department_id
    
    db.commit()
    db.refresh(student)
    return student
```

**Bước 3: Định nghĩa Endpoint ở Router**
Cuối cùng, mở file `app/routers/student.py` để xử lý các mã lỗi tương ứng từ Service.

```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from app.services import student as student_service
from app.schemas.student import StudenUpdatePut, StudentResponse

@router.put("/students/{student_id}", response_model=StudentResponse, status_code=status.HTTP_200_OK)
def update_student_put(student_id: int, student_data: StudenUpdatePut, db: Session = Depends(get_db)):
    result = student_service.put_student(db, student_id, student_data)
    
    if result == "STUDENT_NOT_FOUND":
        raise HTTPException(status_code=404, detail="Sinh viên không tồn tại")
    elif result == "DEPARTMENT_NOT_FOUND":
        raise HTTPException(status_code=400, detail="Mã khoa không tồn tại")
        
    return result
```

**[Giảng viên thay đổi tông giọng, mang tính chất chia sẻ chuyên sâu]**

**Phần mở rộng: Tối ưu với Partial Update (`PATCH`)**
Thông thường, khi cập nhật, người dùng không thay đổi tất cả thông tin. Thay vì bắt client gửi lại toàn bộ dữ liệu, chúng ta có thể sử dụng Partial Update bằng phương thức `PATCH`. Kỹ thuật này sử dụng tham số `exclude_unset=True` trong Pydantic để chỉ cập nhật những trường thực sự được truyền lên.

```python
# Mở file app/services/student.py
def patch_student(db: Session, student_id: int, student_data: StudenUpdatePut):
    student = db.query(StudentModel).filter(StudentModel.id == student_id).first()
    if not student:
        return "STUDENT_NOT_FOUND"
        
    # Lấy các trường đã truyền lên (bỏ qua những trường không gửi)
    update_data = student_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(student, key, value)
        
    try:
        db.commit()
        db.refresh(student)
        return student
    except IntegrityError:
        db.rollback()
        return "DEPARTMENT_NOT_FOUND"
```

Và ở Router (Controller), chúng ta định nghĩa phương thức `@router.patch` để đồng bộ:

```python
@router.patch("/students/{student_id}", response_model=StudentResponse, status_code=status.HTTP_200_OK)
def patch_student_func(student_id: int, student_data: StudenUpdatePut, db: Session = Depends(get_db)):
    result = student_service.patch_student(db, student_id, student_data)
    
    if result == "STUDENT_NOT_FOUND":
        raise HTTPException(status_code=404, detail="Sinh viên không tồn tại")
    elif result == "DEPARTMENT_NOT_FOUND":
        raise HTTPException(status_code=400, detail="Mã khoa không tồn tại do vi phạm khóa ngoại")
        
    return result
```
Áp dụng `PATCH` cùng cách thiết kế linh hoạt này sẽ giúp giảm tải lưu lượng mạng và cải thiện trải nghiệm sử dụng (UX) rất nhiều.

Tóm lại, logic cập nhật là sự kết hợp của việc tìm kiếm đối tượng cần sửa và kiểm soát chặt chẽ các ràng buộc của quan hệ Một - Nhiều thông qua khóa ngoại. Khi nắm vững điều này, các em có thể làm chủ bất kỳ hệ thống quản trị dữ liệu nào.

Cảm ơn các em đã theo dõi, hẹn gặp lại trong các bài học tiếp theo.
