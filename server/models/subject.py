from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from .base import Base


class Subject(Base):
    """Таблица учебных предметов"""
    __tablename__ = 'subjects'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)

    # Связи
    schedule_entries = relationship("Schedule", back_populates="subject")
    grades = relationship("Grade", back_populates="subject")
    homeworks = relationship("Homework", back_populates="subject")

    # Связь с учителями (многие ко многим)
    teachers = relationship("Teacher", secondary="teacher_subjects", back_populates="subjects")