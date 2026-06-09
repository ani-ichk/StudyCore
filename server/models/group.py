from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base


class Class(Base):
    """Таблица классов"""
    __tablename__ = 'classes'

    id = Column(Integer, primary_key=True)
    name = Column(String(20), nullable=False)
    grade_level = Column(Integer)
    letter = Column(String(5))
    year = Column(Integer)
    class_teacher_id = Column(Integer, ForeignKey('teachers.id'))
    classroom_id = Column(Integer, ForeignKey('rooms.id'))

    # Связи
    class_teacher = relationship("Teacher", foreign_keys=[class_teacher_id])
    classroom = relationship("Room", foreign_keys=[classroom_id])
    students = relationship("Student", back_populates="class_")
    schedule_entries = relationship("Schedule", back_populates="class_ref", cascade="all, delete-orphan")
    homeworks = relationship("Homework", back_populates="class_")