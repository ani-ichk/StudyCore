from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from .base import Base
from .enums import TransactionType


class MealAccount(Base):
    """Таблица счетов для питания (привязана к пользователю)"""
    __tablename__ = 'meal_accounts'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), unique=True, nullable=False)
    balance = Column(Float, default=0.0)

    # Связи
    user = relationship("User", back_populates="meal_account")
    transactions = relationship("MealTransaction", back_populates="account", cascade="all, delete-orphan")


class MealTransaction(Base):
    """Таблица транзакций по питанию"""
    __tablename__ = 'meal_transactions'

    id = Column(Integer, primary_key=True)
    account_id = Column(Integer, ForeignKey('meal_accounts.id'), nullable=False)
    amount = Column(Float, nullable=False)
    transaction_type = Column(Enum(TransactionType), nullable=False)
    timestamp = Column(DateTime, default=datetime.now)
    description = Column(String(255))

    # Связи
    account = relationship("MealAccount", back_populates="transactions")