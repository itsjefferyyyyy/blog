import os
from collections.abc import Callable, Iterator

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from .config import settings


class Base(DeclarativeBase):
    pass


def normalise_url(url: str) -> str:
    """Hosts often hand out postgres:// URLs, which SQLAlchemy does not accept."""
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url.removeprefix(prefix)
    return url


def database_url(value: str, on_vercel: bool) -> str:
    url = normalise_url(value)
    if on_vercel and url.startswith("sqlite"):
        raise RuntimeError("Set DATABASE_URL to PostgreSQL. Files on Vercel are not kept.")
    return url


url = database_url(settings.database_url, on_vercel="VERCEL" in os.environ)
if url.startswith("sqlite"):
    options = {"connect_args": {"check_same_thread": False}}
else:
    # Many small instances may share one database behind a connection pooler.
    options = {
        "connect_args": {"prepare_threshold": None},
        "pool_size": 2,
        "max_overflow": 3,
        "pool_recycle": 240,
    }
engine = create_engine(url, pool_pre_ping=True, **options)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


def set_up(engine: Engine, first_run: Callable[[Session], None] | None = None) -> None:
    """Create missing tables. Safe when several instances start at the same moment."""
    with engine.begin() as connection:
        if engine.dialect.name == "postgresql":
            connection.execute(text("SELECT pg_advisory_xact_lock(727274)"))
        Base.metadata.create_all(connection)
        if first_run:
            with Session(connection, expire_on_commit=False) as db:
                first_run(db)


def get_db() -> Iterator[Session]:
    with SessionLocal() as db:
        yield db
