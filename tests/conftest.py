import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock
import uuid
from typing import Generator
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from main import app
from app.db.base import DatabaseInterface, set_database_type
from app.schemas import Task, Status


@pytest.fixture
def client() -> Generator:
    """Фикстура для тестового клиента FastAPI"""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def mock_database() -> Mock:
    """Мок базы данных для unit тестов"""
    mock_db = Mock(spec=DatabaseInterface)
    return mock_db


@pytest.fixture
def sample_task() -> Task:
    """Образец задачи для тестов"""
    return Task(
        id=uuid.uuid4(),
        title="Test Task",
        description="Test Description",
        status=Status.created
    )


@pytest.fixture
def sample_tasks() -> list[Task]:
    """Список образцов задач для тестов"""
    return [
        Task(
            id=uuid.uuid4(),
            title="Task 1",
            description="Description 1",
            status=Status.created
        ),
        Task(
            id=uuid.uuid4(),
            title="Task 2", 
            description="Description 2",
            status=Status.in_progress
        ),
        Task(
            id=uuid.uuid4(),
            title="Task 3",
            description="Description 3", 
            status=Status.done
        )
    ]


@pytest.fixture(autouse=True)
def setup_test_database():
    """Автоматическая настройка тестовой БД"""
    # Используем Redis для тестов (быстрее чем PostgreSQL)
    set_database_type("redis")
    yield
    # Очистка после тестов
    from app.db.base import get_database
    db = get_database()
    if hasattr(db, 'redis_client'):
        db.redis_client.flushdb()
