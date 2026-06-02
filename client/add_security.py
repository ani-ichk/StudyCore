"""Добавление пользователя охраны в БД"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from server.core.database import SessionLocal
from server.scripts.security import PasswordHasher
from server.models import User, Role, UserRole


def add_security_user():
    db = SessionLocal()

    # Создаем роль staff если нет
    staff_role = db.query(Role).filter_by(name="staff").first()
    if not staff_role:
        staff_role = Role(name="staff")
        db.add(staff_role)
        db.flush()
        print("✅ Создана роль 'staff'")

    # Создаем пользователя охраны
    existing = db.query(User).filter_by(login="security").first()

    if existing:
        print(f"⚠️ Пользователь security уже существует!")
        print(f"   Логин: security")
        print(f"   Пароль: security123")
    else:
        user = User(
            login="security",
            password=PasswordHasher.hash_password("security123"),
            surname="Охранников",
            name="Охранник",
            is_active=True
        )
        db.add(user)
        db.flush()

        user_role = UserRole(user_id=user.id, role_id=staff_role.id)
        db.add(user_role)
        db.commit()

        print("=" * 40)
        print("✅ Пользователь охраны создан!")
        print("=" * 40)
        print("📱 Логин: security")
        print("🔑 Пароль: security123")
        print("👮‍♂️ Роль: staff")
        print("=" * 40)

    db.close()


if __name__ == "__main__":
    add_security_user()