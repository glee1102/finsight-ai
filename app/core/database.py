from app.core.config import Config
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    Config.DATABASE_URL,
)

SessionLocal = sessionmaker(bind=engine)
