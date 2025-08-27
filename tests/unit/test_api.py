from unittest.mock import Mock, patch
from uuid import uuid4

from fastapi.testclient import TestClient
import pytest

from app.schemas import Status, Task


class TestTaskAPI:
    """Unit тесты для API эндпоинтов"""
    
    def test_create_task_success(self, client: TestClient):
        """Тест успешного создания задачи"""
        with patch('app.api.get_database') as mock_get_db:
            mock_db = Mock()
            sample_task = Task(
                id=uuid4(),
                title="Test Task",
                description="Test Description",
                status=Status.created
            )
            mock_db.create_task.return_value = sample_task
            mock_get_db.return_value = mock_db
            
            response = client.post("/tasks/", json={
                "title": sample_task.title,
                "description": sample_task.description,
                "status": sample_task.status.value
            })
            
            assert response.status_code == 200
            data = response.json()
            assert data["title"] == sample_task.title
            assert data["description"] == sample_task.description
            assert data["status"] == sample_task.status.value
    
    def test_get_all_tasks_success(self, client: TestClient):
        """Тест получения всех задач"""
        with patch('app.api.get_database') as mock_get_db:
            mock_db = Mock()
            sample_tasks = [
                Task(id=uuid4(), title="Task 1", description="Desc 1", status=Status.created),
                Task(id=uuid4(), title="Task 2", description="Desc 2", status=Status.in_progress),
                Task(id=uuid4(), title="Task 3", description="Desc 3", status=Status.done)
            ]
            mock_db.get_all_tasks.return_value = sample_tasks
            mock_get_db.return_value = mock_db
            
            response = client.get("/tasks/")
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 3
            assert data[0]["title"] == "Task 1"
    
    def test_get_task_by_id_success(self, client: TestClient):
        """Тест получения задачи по ID"""
        with patch('app.api.get_database') as mock_get_db:
            mock_db = Mock()
            sample_task = Task(
                id=uuid4(),
                title="Test Task",
                description="Test Description",
                status=Status.created
            )
            mock_db.get_certain_task.return_value = sample_task
            mock_get_db.return_value = mock_db
            
            response = client.get(f"/tasks/{sample_task.id}")
            
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == str(sample_task.id)
            assert data["title"] == sample_task.title
    
    def test_get_task_by_id_not_found(self, client: TestClient):
        """Тест получения несуществующей задачи"""
        task_id = uuid4()
        with patch('app.api.get_database') as mock_get_db:
            mock_db = Mock()
            mock_db.get_certain_task.return_value = None
            mock_get_db.return_value = mock_db
            
            response = client.get(f"/tasks/{task_id}")
            
            assert response.status_code == 404
            assert response.json()["detail"] == "Task not found"
    
    def test_update_task_success(self, client: TestClient):
        """Тест успешного обновления задачи"""
        with patch('app.api.get_database') as mock_get_db:
            mock_db = Mock()
            sample_task = Task(
                id=uuid4(),
                title="Original Title",
                description="Original Description",
                status=Status.created
            )
            updated_task = Task(
                id=sample_task.id,
                title="Updated Title",
                description=sample_task.description,
                status=Status.done
            )
            mock_db.update_task.return_value = updated_task
            mock_get_db.return_value = mock_db
            
            response = client.patch(f"/tasks/{sample_task.id}", json={
                "title": "Updated Title",
                "status": "done"
            })
            
            assert response.status_code == 200
            data = response.json()
            assert data["title"] == "Updated Title"
            assert data["status"] == "done"
    
    def test_delete_task_success(self, client: TestClient):
        """Тест успешного удаления задачи"""
        task_id = uuid4()
        with patch('app.api.get_database') as mock_get_db:
            mock_db = Mock()
            mock_db.delete_task.return_value = True
            mock_get_db.return_value = mock_db
            
            response = client.delete(f"/tasks/{task_id}")
            
            assert response.status_code == 200
            assert response.json()["message"] == "Task deleted successfully"
    
    def test_delete_task_not_found(self, client: TestClient):
        """Тест удаления несуществующей задачи"""
        task_id = uuid4()
        with patch('app.api.get_database') as mock_get_db:
            mock_db = Mock()
            mock_db.delete_task.return_value = False
            mock_get_db.return_value = mock_db
            
            response = client.delete(f"/tasks/{task_id}")
            
            assert response.status_code == 404
            assert response.json()["detail"] == "Task not found"
