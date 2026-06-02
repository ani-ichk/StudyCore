from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base


class Teacher(Base):
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    qualification = Column(String(100))
    experience = Column(Integer)
    subject_specialization = Column(String(200))

    user = relationship("User", foreign_keys=[user_id])