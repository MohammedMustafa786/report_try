"""Database initialization."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.db.models import Base
from src.utils.config import get_database_path


def init_database():
    """Initialize database and create all tables."""
    db_path = get_database_path()
    print(f"Initializing database at: {db_path}")
    
    engine = create_engine(db_path, echo=False)
    Base.metadata.create_all(engine)
    
    print("✓ Database initialized successfully!")
    print(f"  Tables created: {', '.join(Base.metadata.tables.keys())}")
    
    return engine


def get_session():
    """Get database session."""
    db_path = get_database_path()
    engine = create_engine(db_path, echo=False)
    Session = sessionmaker(bind=engine)
    return Session()


if __name__ == "__main__":
    init_database()
