from fastapi import Depends, HTTPException, status, APIRouter
from sqlalchemy.orm import Session
from database import get_db
from sqlalchemy import text


# Khởi tạo router kèm theo prefix và tag phục vụ cho hiển thị trên swagger
router = APIRouter(prefix="/students", tags=["Students"])


@router.get("/")
def welcome():
    return {"message": "Welcome to Rikei Education"}


@router.get("/test-connection")
def test_connection(db: Session = Depends(get_db)):
    try:
        # Thực hiện câu lệnh truy vấn đơn giản
        db.execute(text("SELECT 1"))

        return {"status": "success", "message": "Kết nối thành công"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Kết nối thất bại. Lỗi: {str(e)}")


@router.post("/students", status_code=status.HTTP_201_CREATED)
def create_student_func():

    return {"message": "Thêm sinh viên thành công", "data": None}


@router.get("/student/{student_id}", status_code=status.HTTP_200_OK)
def get_student_detail():

    return {"message": "Lấy thông tin thành công", "data": None}


@router.get("/students", status_code=status.HTTP_200_OK)
def get_all_student():

    return {"message": "Lấy danh sách tất cả sinh viên thành công", "data": None}


@router.put("/students/{student_id}", status_code=status.HTTP_200_OK)
def update_student_put():
    # Gọi hàm service xử lý logic

    # Kiểm tra kết quả trả về
    return None


@router.delete("/students/{student_id}", status_code=status.HTTP_200_OK)
def delete_student_func():

    return {"message": "Xóa sinh viên thành công", "data": None}
