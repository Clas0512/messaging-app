"""
Database Connection Management Module.

Provides connection pooling, session management, and database initialization
for PostgreSQL using SQLAlchemy.
"""

from contextlib import contextmanager
from typing import Generator, Optional

from sqlalchemy import create_engine, Engine, text
from sqlalchemy.orm import sessionmaker, Session, scoped_session
from sqlalchemy.pool import QueuePool

from ..config import get_config


# Global engine and session factory
_engine: Optional[Engine] = None
_session_factory: Optional[sessionmaker] = None
_scoped_session: Optional[scoped_session] = None


def get_engine() -> Engine:
    """
    Get or create the database engine.
    
    Returns a SQLAlchemy Engine configured for PostgreSQL with connection pooling.
    
    Returns:
        Engine: Configured SQLAlchemy engine.
    """
    global _engine
    
    if _engine is None:
        config = get_config()
        _engine = create_engine(
            config.database.connection_string,
            poolclass=QueuePool,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,  # Check connection health
            pool_recycle=3600,   # Recycle connections after 1 hour
            echo=config.debug,   # Log SQL if debug mode
        )
    
    return _engine


def get_session_factory() -> sessionmaker:
    """
    Get or create the session factory.
    
    Returns:
        sessionmaker: Configured session factory.
    """
    global _session_factory
    
    if _session_factory is None:
        engine = get_engine()
        _session_factory = sessionmaker(
            bind=engine,
            autocommit=False,
            autoflush=False,
            expire_on_commit=False,
        )
    
    return _session_factory


def get_scoped_session() -> scoped_session:
    """
    Get thread-safe scoped session.
    
    Returns:
        scoped_session: Thread-local session.
    """
    global _scoped_session
    
    if _scoped_session is None:
        factory = get_session_factory()
        _scoped_session = scoped_session(factory)
    
    return _scoped_session


@contextmanager
def get_session() -> Generator[Session, None, None]:
    """
    Context manager for database sessions.
    
    Automatically handles commit/rollback and session cleanup.
    
    Yields:
        Session: SQLAlchemy session.
    
    Example:
        with get_session() as session:
            users = session.query(User).all()
    """
    session = get_session_factory()()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_database() -> None:
    """
    Initialize database connection and verify connectivity.
    
    Raises:
        ConnectionError: If unable to connect to database.
    """
    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("Database connection established successfully.")
    except Exception as e:
        raise ConnectionError(f"Failed to connect to database: {e}") from e


def close_database() -> None:
    """
    Close all database connections and clean up resources.
    """
    global _engine, _session_factory, _scoped_session
    
    if _scoped_session is not None:
        _scoped_session.remove()
        _scoped_session = None
    
    if _session_factory is not None:
        _session_factory = None
    
    if _engine is not None:
        _engine.dispose()
        _engine = None
    
    print("Database connections closed.")


def check_database_exists() -> bool:
    """
    Check if the database exists and is accessible.
    
    Returns:
        bool: True if database is accessible, False otherwise.
    """
    try:
        init_database()
        return True
    except ConnectionError:
        return False
