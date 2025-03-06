# app/db/database.py
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings  # Ensure you have a settings.py for DB URL

SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL  # For PostgreSQL, your URL should be like: postgresql://user:password@localhost/dbname

engine = create_engine(SQLALCHEMY_DATABASE_URL)  # Remove check_same_thread from here for PostgreSQL
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
