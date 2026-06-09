from datetime import datetime
from sqlalchemy import Column, Integer, ForeignKey, DateTime, String
from sqlalchemy.orm import relationship
from .base import Base


class Key(Base):
    __tablename__ = 'keys'

    id = Column(Integer, primary_key=True)
    room_id = Column(Integer, ForeignKey('rooms.id'), nullable=False)
    number = Column(String(50), nullable=False, unique=True)
    description = Column(String(255))
    status = Column(String(20), default='available', nullable=False)
    created_at = Column(DateTime, default=datetime.now)

    room = relationship("Room", back_populates="keys")
    key_logs = relationship("KeyLog", back_populates="key", cascade="all, delete-orphan")
    actions = relationship("KeyAction", back_populates="key")
    allowed_roles = relationship("KeyAllowedRole", back_populates="key", cascade="all, delete-orphan")


class KeyAllowedRole(Base):
    __tablename__ = 'key_allowed_roles'

    id = Column(Integer, primary_key=True)
    key_id = Column(Integer, ForeignKey('keys.id'), nullable=False)
    role_id = Column(Integer, ForeignKey('roles.id'), nullable=False)

    key = relationship("Key", back_populates="allowed_roles")
    role = relationship("Role", back_populates="allowed_keys")


class KeyLog(Base):
    __tablename__ = 'key_logs'

    id = Column(Integer, primary_key=True)
    key_id = Column(Integer, ForeignKey('keys.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    issued_at = Column(DateTime, default=datetime.now)
    returned_at = Column(DateTime)

    key = relationship("Key", back_populates="key_logs")
    user = relationship("User", back_populates="key_logs")


class KeyAction(Base):
    __tablename__ = 'key_actions'

    id = Column(Integer, primary_key=True)
    key_id = Column(Integer, ForeignKey('keys.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    action_type = Column(String(50), nullable=False)
    description = Column(String(255))
    created_at = Column(DateTime, default=datetime.now)

    key = relationship("Key", back_populates="actions")
    user = relationship("User", back_populates="key_actions")