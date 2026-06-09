from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from server.core import get_db
from server.schemas import KeyOut, KeyActionCreate, KeyActionOut, KeyHistoryOut
from server.crud.key_system import (
    get_keys, get_key, create_key_action, get_key_actions, get_key_logs,
    update_key_status, get_key_log
)
from server.api.api_v1.auth.dependencies import get_current_user, require_roles
from server.models import User, Key
from .dependencies import can_access_key_room

router = APIRouter()


@router.get("/", response_model=List[KeyOut])
async def get_all_keys(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "security", "director"]))
):
    """Получить список всех ключей"""
    keys = get_keys(db, skip, limit)
    result = []
    for key in keys:
        result.append(KeyOut(
            id=key.id,
            number=key.number,
            room_id=key.room_id,
            room_number=key.room.number if key.room else "",
            status=key.status,
            description=key.description,
            created_at=key.created_at
        ))
    return result


@router.get("/{key_id}", response_model=KeyOut)
async def get_key_by_id(
        key_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "security", "director"]))
):
    """Получить информацию о ключе по ID"""
    key = get_key(db, key_id)
    if not key:
        raise HTTPException(status_code=404, detail="Ключ не найден")

    return KeyOut(
        id=key.id,
        number=key.number,
        room_id=key.room_id,
        room_number=key.room.number if key.room else "",
        status=key.status,
        description=key.description,
        created_at=key.created_at
    )


@router.get("/{key_id}/history", response_model=List[KeyHistoryOut])
async def get_key_history(
        key_id: int,
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "security"]))
):
    """Получить историю операций с ключом"""
    key = get_key(db, key_id)
    if not key:
        raise HTTPException(status_code=404, detail="Ключ не найден")

    logs = get_key_logs(db, key_id, skip, limit)
    result = []
    for log in logs:
        result.append(KeyHistoryOut(
            id=log.id,
            key_id=log.key_id,
            key_number=log.key.number if log.key else "",
            user_id=log.user_id,
            user_name=f"{log.user.surname} {log.user.name}" if log.user else "",
            action_type="issue" if log.returned_at is None else "return",
            description="Выдача ключа" if log.returned_at is None else "Возврат ключа",
            created_at=log.issued_at
        ))
    return result


@router.post("/{key_id}/issue", status_code=status.HTTP_200_OK)
async def issue_key(
        key_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "security"]))
):
    """Выдать ключ"""
    key = get_key(db, key_id)
    if not key:
        raise HTTPException(status_code=404, detail="Ключ не найден")

    if key.status != "available":
        raise HTTPException(status_code=400, detail="Ключ недоступен для выдачи")

    # Обновляем статус ключа
    update_key_status(db, key_id, "issued")

    # Создаем запись в логе выдачи
    from server.crud.key_system import create_key_log
    create_key_log(db, key_id, current_user.id)

    # Создаем действие
    create_key_action(db, key_id, current_user.id, "issue",
                      f"Ключ выдан пользователем {current_user.surname} {current_user.name}")

    return {"message": "Ключ успешно выдан", "key_id": key_id, "status": "issued"}


@router.post("/{key_id}/return", status_code=status.HTTP_200_OK)
async def return_key(
        key_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "security"]))
):
    """Вернуть ключ"""
    key = get_key(db, key_id)
    if not key:
        raise HTTPException(status_code=404, detail="Ключ не найден")

    if key.status != "issued":
        raise HTTPException(status_code=400, detail="Ключ не был выдан")

    # Обновляем статус ключа
    update_key_status(db, key_id, "available")

    # Обновляем лог (отмечаем возврат)
    from server.crud.key_system import update_key_log_return, get_active_key_log
    active_log = get_active_key_log(db, key_id)
    if active_log:
        update_key_log_return(db, active_log.id)

    # Создаем действие
    create_key_action(db, key_id, current_user.id, "return",
                      f"Ключ возвращен пользователем {current_user.surname} {current_user.name}")

    return {"message": "Ключ успешно возвращен", "key_id": key_id, "status": "available"}


@router.post("/{key_id}/actions", response_model=KeyActionOut, status_code=status.HTTP_201_CREATED)
async def create_key_action_endpoint(
        key_id: int,
        action_data: KeyActionCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "security"]))
):
    """Создать действие с ключом (для отчетности)"""
    key = get_key(db, key_id)
    if not key:
        raise HTTPException(status_code=404, detail="Ключ не найден")

    action = create_key_action(
        db,
        key_id,
        current_user.id,
        action_data.action_type,
        action_data.description
    )

    return KeyActionOut(
        id=action.id,
        key_id=action.key_id,
        user_id=action.user_id,
        action_type=action.action_type,
        description=action.description,
        created_at=action.created_at
    )


@router.get("/{key_id}/actions", response_model=List[KeyActionOut])
async def get_key_actions_endpoint(
        key_id: int,
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "security"]))
):
    """Получить все действия с ключом"""
    key = get_key(db, key_id)
    if not key:
        raise HTTPException(status_code=404, detail="Ключ не найден")

    actions = get_key_actions(db, key_id, skip, limit)
    result = []
    for action in actions:
        result.append(KeyActionOut(
            id=action.id,
            key_id=action.key_id,
            user_id=action.user_id,
            action_type=action.action_type,
            description=action.description,
            created_at=action.created_at
        ))
    return result


@router.post("/{key_id}/maintenance", status_code=status.HTTP_200_OK)
async def set_maintenance(
        key_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin"]))
):
    """Перевести ключ на обслуживание (только админ и персонал)"""
    key = get_key(db, key_id)
    if not key:
        raise HTTPException(status_code=404, detail="Ключ не найден")

    update_key_status(db, key_id, "maintenance")
    create_key_action(db, key_id, current_user.id, "maintenance_start", "Ключ отправлен на обслуживание")

    return {"message": "Ключ переведен на обслуживание", "key_id": key_id, "status": "maintenance"}


@router.post("/{key_id}/maintenance-end", status_code=status.HTTP_200_OK)
async def end_maintenance(
        key_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin"]))
):
    """Завершить обслуживание ключа (только админ и персонал)"""
    key = get_key(db, key_id)
    if not key:
        raise HTTPException(status_code=404, detail="Ключ не найден")

    update_key_status(db, key_id, "available")
    create_key_action(db, key_id, current_user.id, "maintenance_end", "Обслуживание ключа завершено")

    return {"message": "Обслуживание ключа завершено", "key_id": key_id, "status": "available"}


@router.post("/{key_id}/report-lost", status_code=status.HTTP_200_OK)
async def report_lost(
        key_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_roles(["admin", "security"]))
):
    """Сообщить о потере ключа"""
    key = get_key(db, key_id)
    if not key:
        raise HTTPException(status_code=404, detail="Ключ не найден")

    update_key_status(db, key_id, "lost")
    create_key_action(db, key_id, current_user.id, "report_lost", "Ключ утерян")

    return {"message": "Отчет о потере ключа зарегистрирован", "key_id": key_id, "status": "lost"}