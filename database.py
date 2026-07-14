import os
import logging
from sqlalchemy import create_engine, Column, BigInteger, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Загружаем настройки
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

# Настройка движка SQLAlchemy
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 1. Сущность Пользователя
class User(Base):
    __tablename__ = "users"
    
    id = Column(BigInteger, primary_key=True, index=True) # Telegram ID
    username = Column(String, nullable=True)
    first_name = Column(String, nullable=True)
    
    # Связь "один-ко-многим"
    interactions = relationship("Interaction", back_populates="user")

# 2. Сущность Диалога
class Interaction(Base):
    __tablename__ = "interactions"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"))
    user_message = Column(Text, nullable=False)
    bot_reply = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="interactions")

# Автоматическое создание физической модели (таблиц) в PostgreSQL
Base.metadata.create_all(bind=engine)

def add_user(user_id, username, first_name):
    """Добавляет нового пользователя в БД."""
    session = SessionLocal()
    try:
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            new_user = User(id=user_id, username=username, first_name=first_name)
            session.add(new_user)
            session.commit()
            logger.info(f"Добавлен новый пользователь: {first_name}")
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка БД при добавлении пользователя: {e}")
    finally:
        session.close()

def save_interaction(user_id, user_message, bot_reply):
    """Сохраняет реплики в историю диалогов."""
    session = SessionLocal()
    try:
        new_interaction = Interaction(user_id=user_id, user_message=user_message, bot_reply=bot_reply)
        session.add(new_interaction)
        session.commit()
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка БД при сохранении диалога: {e}")
    finally:
        session.close()