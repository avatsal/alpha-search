"""
Shared fixtures for all tests.

Uses an in-memory SQLite database seeded once per session so tests are
fast, isolated from production, and don't need a running Postgres.
"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.db.seed import seed_all
from app.db.session import get_session
from app.main import app

SCENARIOS = ["boutique", "ultra_hni", "growth_story", "stressed"]


@pytest.fixture(scope="session")
def engine():
    _engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(_engine)
    with Session(_engine) as session:
        seed_all(session)
    return _engine


@pytest.fixture(scope="session")
def client(engine):
    def _override():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = _override
    # Don't use context manager — avoids triggering lifespan against real DB
    yield TestClient(app, raise_server_exceptions=True)
    app.dependency_overrides.clear()


@pytest.fixture(scope="session")
def db(engine):
    """Direct DB session for tool-level tests."""
    with Session(engine) as session:
        yield session
