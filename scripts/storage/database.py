from sqlalchemy import Engine
from sqlalchemy.orm import Session, sessionmaker


def get_engine(url: str | None = None) -> Engine:
    """Create a SQLAlchemy engine."""
    raise NotImplementedError


def get_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Create a session factory bound to the given engine."""
    raise NotImplementedError
