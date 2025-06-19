from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.model import Base
from app.config.config import settings
import logging

logger = logging.getLogger(__name__)

# Create SQLAlchemy engine
try:
    engine = create_engine(settings.DATABASE_URL)
    logger.info(f"Connected to database at {settings.DATABASE_URL}")
except Exception as e:
    logger.error(f"Error connecting to database: {str(e)}")
    raise

# Create all tables
try:
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully")
except Exception as e:
    logger.error(f"Error creating database tables: {str(e)}")
    raise

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()