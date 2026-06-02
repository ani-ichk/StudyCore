from sqlalchemy import Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    class_id = Column(Integer, ForeignKey("classes.id"))
    birth_date = Column(Date)
    enrollment_date = Column(Date)

    # Связи
    user = relationship("User", back_populates="student_profile")
    class_ = relationship("Class", back_populates="students")
    parents = relationship("Parent", secondary="student_parents", back_populates="students")
    grades = relationship("Grade", back_populates="student")
    meal_account = relationship("MealAccount", back_populates="student", uselist=False, cascade="all, delete-orphan")
    homeworks = relationship("Homework", back_populates="student")