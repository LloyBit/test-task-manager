import pytest
from app.db.postgres import PostgreSQLDatabase
from app.schemas import Task, TaskUpdate, Status


class TestPostgreSQLDatabase:
    """Интеграционные тесты для PostgreSQL"""
    
    @pytest.fixture
    def postgres_db(self):
        """Фикстура для тестовой PostgreSQL БД"""
        # Используем тестовую БД
        connection_string = "postgresql://test_user:test_pass@localhost:5432/test_db"
        db = PostgreSQLDatabase(connection_string)
        yield db
        # Очистка после тестов
        self._cleanup_db(db)
    
    def _cleanup_db(self, db):
        """Очистка тестовой БД"""
        session = db._get_db()
        try:
            session.query(db.TaskModel).delete()
            session.commit()
        finally:
            session.close()
    
    def test_create_task(self, postgres_db: PostgreSQLDatabase):
        """Тест создания задачи в PostgreSQL"""
        task = Task(
            title="Test Task",
            description="Test Description",
            status=Status.created
        )
        
        created_task = postgres_db.create_task(task)
        
        assert created_task.id == task.id
        assert created_task.title == task.title
        assert created_task.description == task.description
        assert created_task.status == task.status
        
        # Проверяем, что задача сохранилась в БД
        saved_task = postgres_db.get_certain_task(task.id)
        assert saved_task is not None
        assert saved_task.id == task.id
    
    def test_get_all_tasks(self, postgres_db: PostgreSQLDatabase):
        """Тест получения всех задач из PostgreSQL"""
        # Создаем несколько задач
        tasks = [
            Task(title=f"Task {i}", description=f"Desc {i}", status=Status.created)
            for i in range(3)
        ]
        
        for task in tasks:
            postgres_db.create_task(task)
        
        all_tasks = postgres_db.get_all_tasks()
        
        assert len(all_tasks) == 3
        task_titles = [task.title for task in all_tasks]
        assert "Task 0" in task_titles
        assert "Task 1" in task_titles
        assert "Task 2" in task_titles
    
    def test_update_task(self, postgres_db: PostgreSQLDatabase):
        """Тест обновления задачи"""
        task = Task(
            title="Original Title",
            description="Original Description",
            status=Status.created
        )
        postgres_db.create_task(task)
        
        update_data = TaskUpdate(
            title="Updated Title",
            status=Status.done
        )
        
        updated_task = postgres_db.update_task(task.id, update_data)
        
        assert updated_task is not None
        assert updated_task.id == task.id
        assert updated_task.title == "Updated Title"
        assert updated_task.description == "Original Description"
        assert updated_task.status == Status.done