import os
import sys
from typing import Generator
from unittest.mock import MagicMock, Mock, patch
import uuid

# Добавляем путь к корневой директории проекта чтобы импортировать main
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
import pytest

from app.db.base import DatabaseInterface, set_database_type
from app.db.postgres import PostgreSQLDatabase
from app.schemas import Status, Task
from main import app


@pytest.fixture
def client() -> Generator:
    """Фикстура для тестового клиента FastAPI"""
    # Убедимся что роутер включен в приложение
    from app.api import router as tasks_router
    if not app.routes:
        app.include_router(tasks_router)
    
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


@pytest.fixture
def mock_postgres_connection():
    """Фикстура для мокового подключения к PostgreSQL"""
    with pytest.MonkeyPatch().context() as m:
        # Мокаем создание engine
        m.setattr('app.db.postgres.create_engine', Mock())
        m.setattr('app.db.postgres.init_db', Mock())
        yield m


@pytest.fixture
def mock_postgres_db():
    """Фикстура для моковой PostgreSQL БД (обновленная для контекстного менеджера)"""
    with patch('app.db.postgres.create_engine') as mock_create_engine:
        
        # Создаем мок engine и session
        mock_engine = MagicMock()
        mock_session = MagicMock()
        mock_create_engine.return_value = mock_engine
        
        # Создаем экземпляр PostgreSQLDatabase с моковыми зависимостями
        connection_string = "postgresql://test_user:test_pass@localhost:5432/test_db"
        db = PostgreSQLDatabase(connection_string)
        
        # Создаем правильный контекстный менеджер
        class MockContextManager:
            def __init__(self, session):
                self.session = session
            
            def __enter__(self):
                return self.session
            
            def __exit__(self, exc_type, exc_val, exc_tb):
                if exc_type is not None:
                    # Если было исключение, вызываем rollback
                    self.session.rollback()
                self.session.close()
        
        # Заменяем метод get_db_session
        db.get_db_session = lambda: MockContextManager(mock_session)
        
        yield db, mock_session, mock_engine