import re
import uuid
from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel, EmailStr, Field, field_validator

app = FastAPI()

PHONE_PATTERN = re.compile(r"^\d{10,11}$")


class StudentRegister(BaseModel):
    full_name: str = Field(..., min_length=3)
    email: EmailStr
    age: int = Field(..., ge=15, le=60)
    phone: str
    course: str
    note: Optional[str] = Field(None, max_length=200)

    @field_validator("full_name")
    @classmethod
    def full_name_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("full_name không được để trống")
        return value.strip()

    @field_validator("phone")
    @classmethod
    def phone_only_digits(cls, value: str) -> str:
        if not PHONE_PATTERN.match(value):
            raise ValueError("phone chỉ được chứa chữ số và có độ dài từ 10 đến 11 số")
        return value

    @field_validator("note")
    @classmethod
    def note_normalize(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        return value.strip().lower()


def generate_registration_code() -> str:
    return "HV" + uuid.uuid4().hex[:8].upper()


@app.post("/students/register", status_code=201)
def register_student(student: StudentRegister):
    student_data = student.model_dump(exclude={"course"})
    student_data["registration_code"] = generate_registration_code()

    return {
        "message": "Đăng ký học viên thành công",
        "data": student_data,
    }