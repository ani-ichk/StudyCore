from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from server.core import get_db
from server.schemas import UserResponse, UserUpdate
from server.crud import get_user_roles, update_user, delete_user
from server.api.api_v1.auth.dependencies import require_roles
from server.models import User, Role, UserRole
from server.scripts.security import PasswordHasher

router = APIRouter()


@router.get("/", response_model=List[UserResponse])
async def get_all_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"]))
):
    """Получить всех пользователей (только админ)"""
    users = db.query(User).offset(skip).limit(limit).all()
    result = []
    for user in users:
        roles = get_user_roles(db, user.id)
        result.append(UserResponse(
            id=user.id,
            login=user.login,
            surname=user.surname,
            name=user.name,
            patronymic=user.patronymic,
            phone=user.phone,
            email=user.email,
            is_active=user.is_active,
            roles=[role.name for role in roles]
        ))
    return result


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"]))
):
    """Получить пользователя по ID"""
    user = db.query(User).get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    roles = get_user_roles(db, user.id)
    return UserResponse(
        id=user.id,
        login=user.login,
        surname=user.surname,
        name=user.name,
        patronymic=user.patronymic,
        phone=user.phone,
        email=user.email,
        is_active=user.is_active,
        roles=[role.name for role in roles]
    )


@router.put("/{user_id}", response_model=UserResponse)
async def update_user_by_id(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"]))
):
    """Обновить пользователя (только админ)"""
    user = db.query(User).get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    if user.login == "admin" and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Нельзя редактировать администратора")

    update_data = user_data.dict(exclude_unset=True)

    # Если передан новый пароль - хэшируем его (без проверки старого для админа)
    if "password" in update_data and update_data["password"]:
        update_data["password"] = PasswordHasher.hash_password(update_data["password"])
        # Удаляем old_password если он есть (не нужен для админа)
        update_data.pop("old_password", None)

    # Обновляем основные поля
    user = update_user(db, user_id, **update_data)

    # Обновление ролей
    if "role_names" in update_data:
        # Удаляем старые связи
        for ur in db.query(UserRole).filter_by(user_id=user.id).all():
            db.delete(ur)
        # Добавляем новые
        for role_name in update_data["role_names"]:
            role = db.query(Role).filter_by(name=role_name).first()
            if role:
                user_role = UserRole(user_id=user.id, role_id=role.id)
                db.add(user_role)

    db.commit()

    roles = get_user_roles(db, user.id)
    return UserResponse(
        id=user.id,
        login=user.login,
        surname=user.surname,
        name=user.name,
        patronymic=user.patronymic,
        phone=user.phone,
        email=user.email,
        is_active=user.is_active,
        roles=[role.name for role in roles]
    )


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_by_id(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"]))
):
    """Удалить пользователя (только админ)"""
    if current_user.id == user_id:
        raise HTTPException(status_code=400, detail="Нельзя удалить самого себя")

    user = db.query(User).get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    if user.login == "admin":
        raise HTTPException(status_code=403, detail="Нельзя удалить администратора")

    if not delete_user(db, user_id):
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    return None