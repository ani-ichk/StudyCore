from sqlalchemy import Column, Integer, String
from .base import Base


class Menu(Base):
    """Таблица меню питания"""
    __tablename__ = 'menus'

    id = Column(Integer, primary_key=True)
    day_of_week = Column(Integer, nullable=False)  # 1-Пн, 2-Вт, 3-Ср, 4-Чт, 5-Пт, 6-Сб
    breakfast = Column(String(500), nullable=True)
    lunch = Column(String(500), nullable=True)
    snack = Column(String(500), nullable=True)
    is_active = Column(Integer, default=1)  # 1-активно, 0-неактивно

    def to_dict(self):
        return {
            "id": self.id,
            "day_of_week": self.day_of_week,
            "breakfast": self.breakfast,
            "lunch": self.lunch,
            "snack": self.snack,
            "is_active": self.is_active
        }