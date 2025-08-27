from uuid import uuid4

import pytest

from app.db.redis import RedisDatabase
from app.schemas import Status, Task, TaskUpdate


class TestRedisDatabase:
    """Интеграционные тесты для Redis"""
    
    @pytest.fixture
    def redis_db(self):
        """Фикстура для тестовой Redis БД"""
        # Используем отдельную БД для тестов
        db = RedisDatabase(host="localhost", port=6379, db=15)
        yield db
        # Очистка после тестов
        db.redis_client.flushdb()
    
    def test_create_task(self, redis_db: RedisDatabase):
        """Тест создания задачи в Redis"""
        task = Task(
            title="Test Task",
            description="Test Description",
            status=Status.created
        )
        
        created_task = redis_db.create_task(task)
        
        assert created_task.id == task.id
        assert created_task.title == task.title
        assert created_task.description == task.description
        assert created_task.status == task.status
        
        # Проверяем, что задача сохранилась в Redis
        saved_task = redis_db.get_certain_task(task.id)
        assert saved_task is not None
        assert saved_task.id == task.id
    
    def test_get_all_tasks(self, redis_db: RedisDatabase):
        """Тест получения всех задач из Redis"""
        # Создаем несколько задач
        tasks = [
            Task(title=f"Task {i}", description=f"Desc {i}", status=Status.created)
            for i in range(3)
        ]
        
        for task in tasks:
            redis_db.create_task(task)
        
        all_tasks = redis_db.get_all_tasks()
        
        assert len(all_tasks) == 3
        task_titles = [task.title for task in all_tasks]
        assert "Task 0" in task_titles
        assert "Task 1" in task_titles
        assert "Task 2" in task_titles
    
    def test_get_certain_task(self, redis_db: RedisDatabase):
        """Тест получения конкретной задачи"""
        task = Task(
            title="Specific Task",
            description="Specific Description",
            status=Status.in_progress
        )
        redis_db.create_task(task)
        
        retrieved_task = redis_db.get_certain_task(task.id)
        
        assert retrieved_task is not None
        assert retrieved_task.id == task.id
        assert retrieved_task.title == task.title
        assert retrieved_task.status == task.status
    
    def test_get_nonexistent_task(self, redis_db: RedisDatabase):
        """Тест получения несуществующей задачи"""
        task_id = uuid4()
        task = redis_db.get_certain_task(task_id)
        
        assert task is None
    
    def test_update_task(self, redis_db: RedisDatabase):
        """Тест обновления задачи"""
        task = Task(
            title="Original Title",
            description="Original Description",
            status=Status.created
        )
        redis_db.create_task(task)
        
        update_data = TaskUpdate(
            title="Updated Title",
            status=Status.done
        )
        
        updated_task = redis_db.update_task(task.id, update_data)
        
        assert updated_task is not None
        assert updated_task.id == task.id
        assert updated_task.title == "Updated Title"
        assert updated_task.description == "Original Description"
        assert updated_task.status == Status.done
    
    def test_update_nonexistent_task(self, redis_db: RedisDatabase):
        """Тест обновления несуществующей задачи"""
        task_id = uuid4()
        update_data = TaskUpdate(title="New Title")
        
        result = redis_db.update_task(task_id, update_data)
        
        assert result is None
    
    def test_delete_task(self, redis_db: RedisDatabase):
        """Тест удаления задачи"""
        task = Task(
            title="To Delete",
            description="Will be deleted",
            status=Status.created
        )
        redis_db.create_task(task)
        
        # Проверяем, что задача существует
        assert redis_db.get_certain_task(task.id) is not None
        
        # Удаляем задачу
        success = redis_db.delete_task(task.id)
        
        assert success is True
        
        # Проверяем, что задача удалена
        assert redis_db.get_certain_task(task.id) is None
    
    def test_delete_nonexistent_task(self, redis_db: RedisDatabase):
        """Тест удаления несуществующей задачи"""
        task_id = uuid4()
        
        success = redis_db.delete_task(task_id)
        
        assert success is False
    
    def test_from_url_methods(self):
        """Тест методов создания из URL"""
        # Тест с redis:// протоколом
        db1 = RedisDatabase.from_url("redis://localhost:6379/1")
        assert db1.redis_client.connection_pool.connection_kwargs['db'] == 1
        
        # Тест без протокола
        db2 = RedisDatabase.from_url("localhost:6379/2")
        assert db2.redis_client.connection_pool.connection_kwargs['db'] == 2
        
        # Тест без БД
        db3 = RedisDatabase.from_url("localhost:6379")
        assert db3.redis_client.connection_pool.connection_kwargs['db'] == 0
        
        # Тест только хост
        db4 = RedisDatabase.from_url("localhost")
        assert db4.redis_client.connection_pool.connection_kwargs['host'] == 'localhost'
        assert db4.redis_client.connection_pool.connection_kwargs['port'] == 6379
    
    def test_get_all_tasks_empty(self, redis_db: RedisDatabase):
        """Тест получения всех задач когда БД пуста"""
        all_tasks = redis_db.get_all_tasks()
        assert all_tasks == []
