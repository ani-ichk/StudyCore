from sqlalchemy import Column, Integer, String, ForeignKey, Table
from sqlalchemy.orm import relationship
from .base import Base

student_parents = Table(
    'student_parents',
    Base.metadata,
    Column('student_id', Integer, ForeignKey('students.id')),
    Column('parent_id', Integer, ForeignKey('parents.id'))
)


class Parent(Base):
    __tablename__ = "parents"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    address = Column(String(200))
    work_phone = Column(String(20))

    # Связи
    user = relationship("User", back_populates="parent_profile")
    students = relationship("Student", secondary=student_parents, back_populates="parents")