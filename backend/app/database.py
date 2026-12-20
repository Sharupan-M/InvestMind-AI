"""
Database setup with SQLAlchemy.

SQLite keeps the whole database in one file (backend/investmind.db by
default, ignored by git). SQLAlchemy lets us work with Python classes
instead of writing SQL by hand.

    engine        -> the connection to the database file
    SessionLocal  -> creates a "session": one unit of work (read/write)
    Base          -> parent class of every table class in app/models/
    init_db()     -> creates missing tables when the server starts
    get_db()      -> FastAPI dependency: one session per request
"""

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

# check_same_thread=False: FastAPI may use a session from a different
# thread than the one that created it, which SQLite blocks by default.
engine = create_engine(settings.database_url,
                       connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def init_db() -> None:
    # Importing the models registers their tables on Base.
    from app.models import market_brief, research_run  # noqa: F401
    Base.metadata.create_all(engine)


def get_db() -> Iterator[Session]:
    """Open a session for one request and always close it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_session_factory() -> sessionmaker:
    """FastAPI dependency for work that outlives the request (background
    analysis jobs open their own session). Tests replace it."""
    return SessionLocal
