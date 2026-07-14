from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


# 1. Định nghĩa chuỗi kết nối (connection string)
DATABASE_URL = "mysql+pymysql://root:22121944@localhost/school_database"

# 2. Khởi tạo đối tượng Engine quản lý Connection Pool
engine = create_engine(DATABASE_URL)

# 3. Khởi tạo Factory SessionLocal dùng để sinh ra Session
SessionLocal = sessionmaker(autoflush=False, bind=engine, autocommit=False)

# Khai báo Base class để định nghĩa các model
Base = declarative_base()

Base.metadata.create_all(bind=engine)


# Generator function quản lý vòng đời của Database sesion
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
