"""Настройка базы данных и служебные программы."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from .config import DB_URL, DB_DIR, DOCUMENTS_DIR
from models import Base
from .seed import seed_database

DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
DB_DIR.mkdir(parents=True, exist_ok=True)

engine = create_engine(DB_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Session:
    """Возвращает сеанс SQLAlchemy для запроса."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_db() -> None:
    """Инициализируйте базу данных, создав все таблицы и заполнив их данными по умолчанию."""
    import models
    
    Base.metadata.create_all(bind=engine)
    
    session = SessionLocal()
    try:
        seed_database(session)
    finally:
        session.close()
