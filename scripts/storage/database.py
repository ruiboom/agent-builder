import os

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker


def get_engine(url: str | None = None) -> Engine:
    """Create a SQLAlchemy engine.

    If no URL is provided, reads DATABASE_URL from the environment.
    """
    if url is None:
        url = os.environ["DATABASE_URL"]
    return create_engine(url)


def get_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Create a session factory bound to the given engine."""
    return sessionmaker(bind=engine)
