import os

# Настройки тестовой базы должны быть заданы до импорта приложения.
os.environ["DB_ADDR"] = "localhost"
os.environ["DB_USER"] = "postgres"
os.environ["DB_PASSWORD"] = "postgres"
os.environ["DB_PORT"] = "5432"
os.environ["DB_NAME"] = "devopslabs_test"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from user_backend.__main__ import app
from user_backend.models.base import Base
from user_backend.models.user import User
import importlib

user_router = importlib.import_module("user_backend.routers.user")


DATABASE_URL = (
    "postgresql+psycopg2://postgres:postgres"
    "@localhost:5432/devopslabs_test"
)

engine = create_engine(DATABASE_URL)
TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


class TestDatabase:
    def __enter__(self):
        self.session = TestingSessionLocal()
        return self.session

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.session.rollback()
        else:
            self.session.commit()

        self.session.close()
        return False


@pytest.fixture(autouse=True)
def prepare_database(monkeypatch):
    monkeypatch.setattr(user_router, "Database", TestDatabase)

    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        db.query(User).delete()
        db.commit()

    yield

    with TestingSessionLocal() as db:
        db.query(User).delete()
        db.commit()


client = TestClient(app)


def test_create_user():
    response = client.post(
        "/api/v1/users/",
        json={"name": "Ivan", "age": 25, "male": True}
    )

    assert response.status_code == 201
    assert isinstance(response.json(), int)


def test_get_existing_user():
    create_response = client.post(
        "/api/v1/users/",
        json={"name": "Ivan", "age": 25, "male": True}
    )
    user_id = create_response.json()

    response = client.get(f"/api/v1/users/{user_id}")

    assert response.status_code == 200
    assert response.json() == {
        "id": user_id,
        "name": "Ivan",
        "age": 25,
        "male": True
    }


def test_get_nonexistent_user():
    response = client.get("/api/v1/users/999999")

    assert response.status_code == 404


def test_get_users():
    client.post(
        "/api/v1/users/",
        json={"name": "Ivan", "age": 25, "male": True}
    )

    response = client.get("/api/v1/users/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Ivan"


def test_update_user():
    create_response = client.post(
        "/api/v1/users/",
        json={"name": "Ivan", "age": 25, "male": True}
    )
    user_id = create_response.json()

    response = client.put(
        f"/api/v1/users/{user_id}",
        json={"name": "Petr", "age": 30}
    )

    assert response.status_code == 204

    updated_user = client.get(f"/api/v1/users/{user_id}")

    assert updated_user.status_code == 200
    assert updated_user.json()["name"] == "Petr"
    assert updated_user.json()["age"] == 30
    assert updated_user.json()["male"] is True


def test_delete_user():
    create_response = client.post(
        "/api/v1/users/",
        json={"name": "Ivan", "age": 25, "male": True}
    )
    user_id = create_response.json()

    response = client.delete(f"/api/v1/users/{user_id}")

    assert response.status_code == 204

    deleted_user = client.get(f"/api/v1/users/{user_id}")

    assert deleted_user.status_code == 404
