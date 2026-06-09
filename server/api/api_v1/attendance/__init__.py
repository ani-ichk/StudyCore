from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from server.core import get_db
from server.api.api_v1.auth.dependencies import get_current_user
from server.models import User, AttendanceLog

router = APIRouter()


@router.get("/today-stats")
async def get_today_attendance_stats(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получение статистики посещаемости за сегодня"""
    today = datetime.now().date()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    # Все записи за сегодня
    today_logs = db.query(AttendanceLog).filter(
        AttendanceLog.timestamp >= today_start,
        AttendanceLog.timestamp <= today_end
    ).all()

    # Уникальные пользователи за сегодня
    unique_users = set()
    entries = 0
    exits = 0

    for log in today_logs:
        unique_users.add(log.user_id)
        if log.event_type == "IN":
            entries += 1
        elif log.event_type == "OUT":
            exits += 1

    # Кто сейчас внутри (вошли, но не вышли)
    currently_inside = 0
    for user_id in unique_users:
        user_logs = [l for l in today_logs if l.user_id == user_id]
        if user_logs:
            last_event = max(user_logs, key=lambda x: x.timestamp)
            if last_event.event_type == "IN":
                currently_inside += 1

    return {
        "total": len(unique_users),
        "entered": entries,
        "exited": exits,
        "currently_inside": currently_inside
    }



@router.get("/history")
async def get_attendance_history(
        user_id: int = None,
        limit: int = 50,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получение истории посещаемости"""
    query = db.query(AttendanceLog)

    if user_id:
        user_roles = [role.name for role in current_user.roles]
        if current_user.id != user_id and "admin" not in user_roles:
            raise HTTPException(status_code=403, detail="Нет доступа")
        query = query.filter(AttendanceLog.user_id == user_id)

    logs = query.order_by(AttendanceLog.timestamp.desc()).limit(limit).all()

    result = []
    for log in logs:
        user = db.query(User).get(log.user_id)
        result.append({
            "id": log.id,
            "user_id": log.user_id,
            "user_name": f"{user.surname} {user.name}" if user else "Unknown",
            "event_type": log.event_type,
            "event_name": "Вход" if log.event_type == "IN" else "Выход",
            "timestamp": log.timestamp.isoformat(),
            "status": "success"
        })

    return result