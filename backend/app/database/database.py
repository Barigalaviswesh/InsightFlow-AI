from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
import os

# Load .env file
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise Exception("DATABASE_URL not found in .env file")

# PostgreSQL Engine
engine = create_engine(
    DATABASE_URL,
    echo=True  # Shows SQL queries in terminal (optional)
)

# Session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base Model
Base = declarative_base()


# Dependency (will be useful later for Authentication & APIs)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()