from sqlalchemy import Column, Integer, String, ForeignKey, Table
from sqlalchemy.orm import relationship
from .base import Base


# Связующая таблица для учителей и предметов
teacher_subjects = Table(
    'teacher_subjects',
    Base.metadata,
    Column('teacher_id', Integer, ForeignKey('teachers.id')),
    Column('subject_id', Integer, ForeignKey('subjects.id'))
)


class Teacher(Base):
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    qualification = Column(String(100))
    experience = Column(Integer)
    subject_specialization = Column(String(200))

    user = relationship("User", foreign_keys=[user_id])
    subjects = relationship("Subject", secondary=teacher_subjects, back_populates="teachers")