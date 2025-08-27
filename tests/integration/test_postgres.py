import pytest
from unittest.mock import patch, MagicMock
from app.db.postgres import PostgreSQLDatabase
from app.db.models import TaskModel
from app.schemas import Task, TaskUpdate, Status
import uuid


class TestPostgreSQLDatabaseMock:
    """Интеграционные тесты для PostgreSQL с моковой БД"""
    
    def test_create_task_mock(self, mock_postgres_db):
        """Тест создания задачи в моковой PostgreSQL"""
        db, mock_session, mock_engine = mock_postgres_db
        
        # Создаем тестовую задачу
        task = Task(
            title="Test Task",
            description="Test Description",
            status=Status.created
        )
        
        # Мокаем поведение сессии
        mock_db_task = MagicMock()
        mock_db_task.id = task.id 
        mock_db_task.title = task.title
        mock_db_task.description = task.description
        mock_db_task.status = task.status
        
        mock_session.add.return_value = None
        mock_session.flush.return_value = None
        mock_session.refresh.return_value = None
        
        # Вызываем метод создания задачи
        created_task = db.create_task(task)
        
        # Проверяем что задача была добавлена в сессию
        mock_session.add.assert_called_once()
        mock_session.flush.assert_called_once()
        mock_session.refresh.assert_called_once()
        
        # Проверяем результат
        assert created_task.id == task.id
        assert created_task.title == task.title
        assert created_task.description == task.description
        assert created_task.status == task.status
    
    def test_get_all_tasks_mock(self, mock_postgres_db):
        """Тест получения всех задач из моковой PostgreSQL"""
        db, mock_session, mock_engine = mock_postgres_db
        
        # Создаем моковые задачи в БД с правильными UUID
        task_ids = [uuid.uuid4() for _ in range(3)]
        mock_tasks = [
            MagicMock(id=task_ids[i], title=f"Task {i}", description=f"Desc {i}", status=Status.created)
            for i in range(3)
        ]
        
        # Мокаем запрос
        mock_query = MagicMock()
        mock_query.all.return_value = mock_tasks
        mock_session.query.return_value = mock_query
        
        # Вызываем метод получения всех задач
        all_tasks = db.get_all_tasks()
        
        # Проверяем что запрос был выполнен
        mock_session.query.assert_called_once_with(TaskModel)
        mock_query.all.assert_called_once()
        
        # Проверяем результат
        assert len(all_tasks) == 3
        for i, task in enumerate(all_tasks):
            assert task.id == task_ids[i]
            assert task.title == f"Task {i}"
            assert task.description == f"Desc {i}"
            assert task.status == Status.created
    
    def test_get_certain_task_mock(self, mock_postgres_db):
        """Тест получения конкретной задачи из моковой PostgreSQL"""
        db, mock_session, mock_engine = mock_postgres_db
        
        # Создаем моковую задачу с правильным UUID
        task_id = uuid.uuid4()
        mock_task = MagicMock(
            id=task_id,
            title="Test Task",
            description="Test Description",
            status=Status.created
        )
        
        # Мокаем запрос
        mock_query = MagicMock()
        mock_query.filter.return_value.first.return_value = mock_task
        mock_session.query.return_value = mock_query
        
        # Вызываем метод получения задачи
        result_task = db.get_certain_task(task_id)
        
        # Проверяем что запрос был выполнен
        mock_session.query.assert_called_once_with(TaskModel)
        
        # Проверяем результат
        assert result_task.id == task_id
        assert result_task.title == "Test Task"
        assert result_task.description == "Test Description"
        assert result_task.status == Status.created
    
    def test_update_task_mock(self, mock_postgres_db):
        """Тест обновления задачи в моковой PostgreSQL"""
        db, mock_session, mock_engine = mock_postgres_db
        
        # Создаем моковую задачу с правильным UUID
        task_id = uuid.uuid4()
        mock_task = MagicMock(
            id=task_id,
            title="Original Title",
            description="Original Description",
            status=Status.created
        )
        
        # Мокаем запрос
        mock_query = MagicMock()
        mock_query.filter.return_value.first.return_value = mock_task
        mock_session.query.return_value = mock_query
        
        # Создаем данные для обновления
        update_data = TaskUpdate(
            title="Updated Title",
            status=Status.done
        )
        
        # Вызываем метод обновления задачи
        updated_task = db.update_task(task_id, update_data)
        
        # Проверяем что запрос был выполнен
        mock_session.query.assert_called_once_with(TaskModel)
        mock_session.flush.assert_called_once()
        mock_session.refresh.assert_called_once()
        
        # Проверяем результат
        assert updated_task.id == task_id
        assert updated_task.title == "Updated Title"
        assert updated_task.description == "Original Description"
        assert updated_task.status == Status.done
    
    def test_delete_task_mock(self, mock_postgres_db):
        """Тест удаления задачи из моковой PostgreSQL"""
        db, mock_session, mock_engine = mock_postgres_db
        
        # Создаем моковую задачу с правильным UUID
        task_id = uuid.uuid4()
        mock_task = MagicMock(id=task_id)
        
        # Мокаем запрос
        mock_query = MagicMock()
        mock_query.filter.return_value.first.return_value = mock_task
        mock_session.query.return_value = mock_query
        
        # Вызываем метод удаления задачи
        result = db.delete_task(task_id)
        
        # Проверяем что запрос был выполнен
        mock_session.query.assert_called_once_with(TaskModel)
        mock_session.delete.assert_called_once_with(mock_task)
        
        # Проверяем результат
        assert result is True
    
    def test_delete_task_not_found_mock(self, mock_postgres_db):
        """Тест удаления несуществующей задачи из моковой PostgreSQL"""
        db, mock_session, mock_engine = mock_postgres_db
        
        # Мокаем запрос - задача не найдена
        mock_query = MagicMock()
        mock_query.filter.return_value.first.return_value = None
        mock_session.query.return_value = mock_query
        
        # Вызываем метод удаления задачи
        result = db.delete_task(uuid.uuid4())
        
        # Проверяем что запрос был выполнен
        mock_session.query.assert_called_once_with(TaskModel)
        
        # Проверяем что удаление не было выполнено
        mock_session.delete.assert_not_called()
        
        # Проверяем результат
        assert result is False

    def test_update_task_not_found(self, mock_postgres_db):
        """Тест обновления несуществующей задачи"""
        db, mock_session, mock_engine = mock_postgres_db
        
        task_id = uuid.uuid4()
        
        # Мокаем запрос - задача не найдена
        mock_query = MagicMock()
        mock_query.filter.return_value.first.return_value = None
        mock_session.query.return_value = mock_query
        
        # Создаем данные для обновления
        update_data = TaskUpdate(
            title="Updated Title",
            status=Status.done
        )
        
        # Вызываем метод обновления задачи
        result = db.update_task(task_id, update_data)
        
        # Проверяем результат
        assert result is None
        mock_session.query.assert_called_once_with(TaskModel)