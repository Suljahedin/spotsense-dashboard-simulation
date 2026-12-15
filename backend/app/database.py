from pathlib import Path

from sqlalchemy import Engine
from sqlmodel import Session, SQLModel, create_engine, select

from app.models import Spot, SpotStatus

DB_PATH = Path(__file__).resolve().parent.parent / "spotsense.db"

# check_same_thread=False: FastAPI runs sync endpoints in a thread pool.
engine = create_engine(
    f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False}
)

SEED_SPOTS = [
    ("A-01", SpotStatus.free),
    ("A-02", SpotStatus.occupied),
    ("A-03", SpotStatus.free),
    ("A-04", SpotStatus.free),
    ("B-01", SpotStatus.occupied),
    ("B-02", SpotStatus.free),
    ("B-03", SpotStatus.occupied),
    ("B-04", SpotStatus.free),
]


def init_db(engine: Engine) -> None:
    """Create tables and insert example spots if the table is empty."""
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        if session.exec(select(Spot)).first() is None:
            session.add_all(Spot(label=label, status=status) for label, status in SEED_SPOTS)
            session.commit()


def get_session():
    """FastAPI dependency: one database session per request."""
    with Session(engine) as session:
        yield session
