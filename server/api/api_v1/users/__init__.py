from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from server.core import get_db
from server.schemas import UserResponse, UserUpdate, UserCreate
from server.crud import get_user_roles, update_user, delete_user, add_user_with_roles
from server.api.api_v1.auth.dependencies import get_current_user, require_roles
from server.models import User, Role, UserRole
from server.scripts.security import PasswordHasher

router = APIRouter()

# Словарь для преобразования ролей на русский
ROLE_TRANSLATIONS = {
    "admin": "Администратор",
    "teacher": "Учитель",
    "student": "Ученик",
    "parent": "Родитель",
    "deputy": "Завуч",
    "security": "Охранник",
    "cashier": "Кассир",
    "librarian": "Библиотекарь",
    "director": "Директор",
    "staff": "Персонал"
}


def translate_roles(roles: List[str]) -> List[str]:
    """Переводит роли на русский язык"""
    return [ROLE_TRANSLATIONS.get(role, role) for role in roles]


# ========== СОЗДАНИЕ ПОЛЬЗОВАТЕЛЯ (только админ) ==========
@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
        user_data: UserCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin"]))
):
    """Создать нового пользователя (только администратор)"""

    # Проверяем, не существует ли пользователь с таким логином
    existing_user = db.query(User).filter(User.login == user_data.login).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Пользователь с логином '{user_data.login}' уже существует"
        )

    # Проверяем email на уникальность (если указан)
    if user_data.email:
        existing_email = db.query(User).filter(User.email == user_data.email).first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Пользователь с email '{user_data.email}' уже существует"
            )

    # Проверяем, что все роли существуют
    for role_name in user_data.role_names:
        role = db.query(Role).filter(Role.name == role_name).first()
        if not role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Роль '{role_name}' не существует"
            )

    # Создаем пользователя с ролями
    try:
        user = add_user_with_roles(
            session=db,
            login=user_data.login,
            password=user_data.password,
            surname=user_data.surname,
            name=user_data.name,
            role_names=user_data.role_names,
            patronymic=user_data.patronymic,
            phone=user_data.phone,
            email=user_data.email
        )

        db.commit()
        db.refresh(user)

        # Получаем роли для ответа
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
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при создании пользователя: {str(e)}"
        )


# ========== ПОЛУЧЕНИЕ ВСЕХ ПОЛЬЗОВАТЕЛЕЙ ==========
@router.get("/", response_model=List[UserResponse])
async def get_all_users(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "deputy", "director", "librarian", "security"]))
):
    """Получить всех пользователей"""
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


# ========== ПОЛУЧЕНИЕ ПОЛЬЗОВАТЕЛЯ ПО ID ==========
@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
        user_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin"]))
):
    """Получить пользователя по ID (только админ)"""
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


# ========== ОБНОВЛЕНИЕ ПОЛЬЗОВАТЕЛЯ ==========
@router.put("/{user_id}", response_model=UserResponse)
async def update_user_by_id(
        user_id: int,
        user_data: UserUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)  # ← ИЗМЕНЕНО! Теперь не только админ
):
    """
    Обновить пользователя.
    - Администратор может обновить любого пользователя (включая роли)
    - Обычный пользователь может обновить только свой профиль (без смены ролей)
    """
    user = db.query(User).get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    # Проверка прав доступа
    is_admin = "admin" in [role.name for role in current_user.roles]
    is_self = current_user.id == user_id

    # Если не админ и не свой профиль - доступ запрещен
    if not is_admin and not is_self:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для редактирования этого пользователя"
        )

    # Запрещаем редактирование чужого администратора
    if user.login == "admin" and not is_self:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нельзя редактировать администратора"
        )

    # Подготовка данных для обновления
    update_data = user_data.dict(exclude_unset=True)

    # Если передан новый пароль - хэшируем его
    if "password" in update_data and update_data["password"]:
        update_data["password"] = PasswordHasher.hash_password(update_data["password"])
        update_data.pop("old_password", None)

    # Если пользователь не админ - запрещаем менять роли и статус
    if not is_admin:
        update_data.pop("role_names", None)
        update_data.pop("is_active", None)

    # Обновляем основные поля
    for key, value in update_data.items():
        if hasattr(user, key) and value is not None:
            setattr(user, key, value)

    # Обновление ролей (только для админа)
    if is_admin and "role_names" in update_data:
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
    db.refresh(user)

    # Получаем обновленные роли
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


# ========== ОБНОВЛЕНИЕ СВОЕГО ПРОФИЛЯ (альтернативный эндпоинт) ==========
@router.put("/profile/me", response_model=UserResponse)
async def update_own_profile(
        user_data: UserUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """
    Обновление своего профиля (для обычных пользователей).
    Не позволяет менять роли и статус активности.
    """
    user = db.query(User).get(current_user.id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    update_data = user_data.dict(exclude_unset=True)

    # Запрещаем менять login, roles и is_active
    update_data.pop("login", None)
    update_data.pop("role_names", None)
    update_data.pop("is_active", None)

    # Если передан новый пароль - хэшируем его
    if "password" in update_data and update_data["password"]:
        if len(update_data["password"]) < 8:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Пароль должен содержать минимум 8 символов"
            )
        update_data["password"] = PasswordHasher.hash_password(update_data["password"])
    else:
        update_data.pop("password", None)

    # Обновляем основные поля
    for key, value in update_data.items():
        if hasattr(user, key) and value is not None:
            setattr(user, key, value)

    db.commit()
    db.refresh(user)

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


# ========== УДАЛЕНИЕ ПОЛЬЗОВАТЕЛЯ ==========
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