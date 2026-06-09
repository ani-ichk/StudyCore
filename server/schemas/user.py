from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
import re


class UserBase(BaseModel):
    login: str
    surname: str
    name: str
    patronymic: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None


class UserCreate(UserBase):
    password: str
    role_names: List[str]

    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('Пароль должен содержать минимум 8 символов')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Пароль должен содержать хотя бы одну заглавную букву')
        if not re.search(r'[a-z]', v):
            raise ValueError('Пароль должен содержать хотя бы одну строчную букву')
        if not re.search(r'\d', v):
            raise ValueError('Пароль должен содержать хотя бы одну цифру')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Пароль должен содержать хотя бы один спецсимвол')
        return v

    @field_validator('login')
    @classmethod
    def validate_login(cls, v: str) -> str:
        if len(v) < 3:
            raise ValueError('Логин должен содержать минимум 3 символа')
        if not re.match(r'^[a-zA-Z0-9_]+$', v):
            raise ValueError('Логин может содержать только буквы, цифры и подчеркивание')
        return v

    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v.strip():
            # Простая проверка: цифры, пробелы, +, -, (, )
            cleaned = re.sub(r'[\s\-\(\)]', '', v)
            if not re.match(r'^\+?\d{10,15}$', cleaned):
                raise ValueError('Неверный формат телефона. Пример: +7 (999) 123-45-67')
        return v


class UserUpdate(BaseModel):
    surname: Optional[str] = None
    name: Optional[str] = None
    patronymic: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None
    login: Optional[str] = None
    role_names: Optional[List[str]] = None

    @field_validator('password')
    @classmethod
    def validate_password(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            if len(v) < 8:
                raise ValueError('Пароль должен содержать минимум 8 символов')
            if not re.search(r'[A-Z]', v):
                raise ValueError('Пароль должен содержать хотя бы одну заглавную букву')
            if not re.search(r'[a-z]', v):
                raise ValueError('Пароль должен содержать хотя бы одну строчную букву')
            if not re.search(r'\d', v):
                raise ValueError('Пароль должен содержать хотя бы одну цифру')
            if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
                raise ValueError('Пароль должен содержать хотя бы один спецсимвол')
        return v

    @field_validator('login')
    @classmethod
    def validate_login(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            if len(v) < 3:
                raise ValueError('Логин должен содержать минимум 3 символа')
            if not re.match(r'^[a-zA-Z0-9_]+$', v):
                raise ValueError('Логин может содержать только буквы, цифры и подчеркивание')
        return v

    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v.strip():
            cleaned = re.sub(r'[\s\-\(\)]', '', v)
            if not re.match(r'^\+?\d{10,15}$', cleaned):
                raise ValueError('Неверный формат телефона. Пример: +7 (999) 123-45-67')
        return v


class UserResponse(BaseModel):
    id: int
    login: str
    surname: str
    name: str
    patronymic: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    is_active: bool = True
    roles: List[str] = []

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    login: str
    password: str