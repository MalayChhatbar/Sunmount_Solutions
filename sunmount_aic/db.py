from contextlib import contextmanager
from pathlib import Path

from sqlmodel import Session, SQLModel, create_engine

DATA_DIR = Path("data")
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "sunmount.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)


def get_session_gen():
    """Raw generator for FastAPI Depends."""
    with Session(engine) as session:
        yield session


@contextmanager
def get_session():
    """Context manager for use in scripts (with get_session() as s:)."""
    with Session(engine) as session:
        yield session
