import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from unittest.mock import AsyncMock, patch

from main import app
from database import Base, get_db
import models
import auth

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

mock_redis = AsyncMock()
mock_redis.get.return_value = None
auth.redis_client = mock_redis


@pytest.fixture(scope="session", autouse=True)
def prepare_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def client(session):
    def override_get_db():
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db

    with patch("main.FastAPILimiter.init", new_callable=AsyncMock):
        yield TestClient(app)


@pytest.fixture(scope="function")
def test_user(session):
    user = session.query(models.User).filter_by(email="test@example.com").first()
    if not user:
        user = models.User(
            email="test@example.com",
            password=auth.get_password_hash("testpassword"),
            confirmed=True,
            role=models.Role.user,
        )
        session.add(user)
        session.commit()
        session.refresh(user)
    return user


@pytest.fixture(scope="function")
def token(test_user):
    return auth.create_access_token(data={"sub": test_user.email})
