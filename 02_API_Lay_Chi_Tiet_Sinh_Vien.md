# Kịch bản: API lấy chi tiết sinh viên

Chào mừng các em đã quay trở lại với hệ thống Elearning của Rikkei Education, trong nội dung bài học này, chúng ta sẽ cùng nhau tìm hiểu về cách xây dựng API lấy chi tiết một sinh viên.

**[Giảng viên hướng mắt về phía camera, nét mặt nghiêm túc]**

Cũng giống như khi lấy danh sách, khi xem chi tiết hồ sơ của một sinh viên, hệ thống bắt buộc phải hiển thị tên Khoa mà sinh viên đang theo học thay vì chỉ hiển thị một mã `department_id` vô hồn. Thông qua mối quan hệ Một - Nhiều đã được thiết lập bằng khóa ngoại, SQLAlchemy giúp chúng ta dễ dàng truy xuất thông tin của bảng cha (Khoa) từ bảng con (Sinh viên) chỉ bằng một câu truy vấn duy nhất. Nếu sinh viên không tồn tại, chúng ta cũng cần phải trả về lỗi 404 Not Found.

Bây giờ chúng ta cùng chuyển sang phần tiếp theo, đó là bắt tay vào code. Chúng ta sẽ làm việc trên 2 file chính là Service và Router. Schema `StudentResponse` đã được chúng ta tạo ở bài trước, nên có thể sử dụng lại luôn.

**Bước 1: Viết logic ở file Service**
Mở file `app/services/student.py`. Hàm `get_student` sẽ nhận vào `student_id` và query DB.

**[Giảng viên chỉ tay vào dòng code query `.filter()`]**
```python
from sqlalchemy.orm import Session, joinedload
from app.models.student import StudentModel

def get_student(db: Session, student_id: int):
    # Tìm kiếm sinh viên theo ID, join sẵn với bảng Department
    return db.query(StudentModel).options(joinedload(StudentModel.department)).filter(StudentModel.id == student_id).first()
```
Như các em thấy, câu lệnh `.filter()` giúp chúng ta lọc đúng bản ghi sinh viên mong muốn, trong khi `joinedload` xử lý lấy thông tin Khoa qua quan hệ 1-N.

**Bước 2: Định nghĩa Endpoint ở Router**
Mở file `app/routers/student.py`, cập nhật endpoint lấy chi tiết.

```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from app.services import student as student_service
from app.schemas.student import StudentResponse

@router.get("/student/{student_id}", response_model=StudentResponse, status_code=status.HTTP_200_OK)
def get_student_detail(student_id: int, db: Session = Depends(get_db)):
    student = student_service.get_student(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Sinh viên không tồn tại")
    return student
```

**[Giảng viên thay đổi tông giọng, mang tính chất chia sẻ chuyên sâu]**

**Phần mở rộng: Tối ưu bằng Dependency Injection**
Trong các project thực tế, logic kiểm tra "Sinh viên có tồn tại hay không" sẽ được lặp đi lặp lại ở rất nhiều API (như Cập nhật, Xóa). Thay vì viết lại đoạn `raise HTTPException`, các em có thể tối ưu bằng cách tạo một Dependency riêng.

```python
def get_student_or_404(student_id: int, db: Session = Depends(get_db)):
    student = student_service.get_student(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Sinh viên không tồn tại")
    return student
```
Và trong file Router (Controller), thay vì phải lặp lại logic if-else, chúng ta chỉ cần gọi trực tiếp hàm Dependency vừa tạo:

```python
@router.get("/student/{student_id}", response_model=StudentResponse, status_code=status.HTTP_200_OK)
def get_student_detail(student: StudentModel = Depends(get_student_or_404)):
    # Biến student ở đây chắc chắn đã tồn tại, nếu không đã bị trả về lỗi 404 từ Dependency
    return student
```
Cách này giúp Router cực kỳ ngắn gọn, code vô cùng clean và dễ bảo trì.

**[Giảng viên mỉm cười nhẹ]**
Tóm lại, thao tác lấy chi tiết sinh viên vô cùng đơn giản nhưng lại rất quan trọng để đảm bảo tính chính xác của dữ liệu hiển thị. Mối quan hệ Một - Nhiều giữa bảng Sinh viên và Khoa được thể hiện rất rõ qua việc chúng ta query thông tin cha từ thông tin con.

Cảm ơn các em đã theo dõi, hẹn gặp lại trong các bài học tiếp theo.
