import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

from app.database import get_session
from app.main import app


@pytest.fixture
def engine(tmp_path):
    """A fresh SQLite file per test, so the real spotsense.db is never touched."""
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}", connect_args={"check_same_thread": False}
    )
    SQLModel.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def client(engine):
    def get_test_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = get_test_session
    # Not used as a context manager, so the lifespan (real DB seeding) does not run.
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def make_spot(client):
    def _make_spot(label: str, status: str = "free") -> dict:
        response = client.post("/spots", json={"label": label, "status": status})
        assert response.status_code == 201
        return response.json()

    return _make_spot
