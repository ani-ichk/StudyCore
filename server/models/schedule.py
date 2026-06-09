from sqlalchemy import Column, Integer, ForeignKey, String, Time, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .base import Base


class Schedule(Base):
    """Таблица расписания"""
    __tablename__ = 'schedule'

    id = Column(Integer, primary_key=True)
    class_id = Column(Integer, ForeignKey('classes.id'), nullable=False)
    subject_id = Column(Integer, ForeignKey('subjects.id'), nullable=False)
    teacher_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    classroom_id = Column(Integer, ForeignKey('rooms.id'), nullable=False)
    day_of_week = Column(Integer, nullable=False)  # 1-Пн, 2-Вт, 3-Ср, 4-Чт, 5-Пт, 6-Сб
    lesson_number = Column(Integer, nullable=False)  # 1, 2, 3...
    start_time = Column(Time, nullable=True)
    end_time = Column(Time, nullable=True)


    # Связи
    class_ref = relationship("Class", back_populates="schedule_entries", foreign_keys=[class_id])
    subject = relationship("Subject", back_populates="schedule_entries")
    teacher = relationship("User", foreign_keys=[teacher_id])
    classroom = relationship("Room", back_populates="schedule_entries")