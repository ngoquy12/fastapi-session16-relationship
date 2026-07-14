from pydantic import BaseModel


class StudentCreate(BaseModel):
    id: int
    full_name: str
    email: str


class StudenUpdatePut(BaseModel):
    full_name: str
    email: str
