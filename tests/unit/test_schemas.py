import pytest
from uuid import uuid4
from app.schemas import Task, TaskUpdate, Status


class TestTaskSchema:
    """Тесты для схемы Task"""
    
    def test_create_task_with_id(self):
        """Тест создания задачи с указанным ID"""
        task_id = uuid4()
        task = Task(
            id=task_id,
            title="Test Task",
            description="Test Description",
            status=Status.created
        )
        
        assert task.id == task_id
        assert task.title == "Test Task"
        assert task.description == "Test Description"
        assert task.status == Status.created
    
    def test_create_task_without_id(self):
        """Тест создания задачи без ID (должен сгенерироваться автоматически)"""
        task = Task(
            title="Test Task",
            description="Test Description", 
            status=Status.created
        )
        
        assert task.id is not None
        assert isinstance(task.id, uuid4().__class__)
        assert task.title == "Test Task"
    
    def test_status_enum(self):
        """Тест enum статусов"""
        assert Status.created == "created"
        assert Status.in_progress == "in_progress"
        assert Status.done == "done"


class TestTaskUpdateSchema:
    """Тесты для схемы TaskUpdate"""
    
    def test_partial_update(self):
        """Тест частичного обновления"""
        update = TaskUpdate(title="New Title")
        
        data = update.model_dump(exclude_unset=True)
        assert data == {"title": "New Title"}
    
    def test_full_update(self):
        """Тест полного обновления"""
        update = TaskUpdate(
            title="New Title",
            description="New Description",
            status=Status.done
        )
        
        data = update.model_dump(exclude_unset=True)
        assert data == {
            "title": "New Title",
            "description": "New Description", 
            "status": "done"
        }
