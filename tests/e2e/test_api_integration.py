import pytest
from fastapi.testclient import TestClient

from main import app

class TestAPIIntegration:
    """End-to-End тесты API"""
    
    @pytest.fixture
    def client(self):
        """Тестовый клиент с реальной Redis БД"""
        with TestClient(app) as test_client:
            yield test_client
    
    def test_full_task_lifecycle(self, client: TestClient):
        """Тест полного жизненного цикла задачи"""
        # 1. Создание задачи
        create_response = client.post("/tasks/", json={
            "title": "E2E Test Task",
            "description": "E2E Test Description",
            "status": "created"
        })
        
        assert create_response.status_code == 200
        created_task = create_response.json()
        task_id = created_task["id"]
        
        assert created_task["title"] == "E2E Test Task"
        assert created_task["status"] == "created"
        
        # 2. Получение задачи
        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200
        retrieved_task = get_response.json()
        assert retrieved_task["id"] == task_id
        
        # 3. Обновление задачи
        update_response = client.patch(f"/tasks/{task_id}", json={
            "title": "Updated E2E Task",
            "status": "in_progress"
        })
        assert update_response.status_code == 200
        updated_task = update_response.json()
        assert updated_task["title"] == "Updated E2E Task"
        assert updated_task["status"] == "in_progress"
        
        # 4. Получение всех задач
        all_tasks_response = client.get("/tasks/")
        assert all_tasks_response.status_code == 200
        all_tasks = all_tasks_response.json()
        assert len(all_tasks) >= 1
        
        # 5. Удаление задачи
        delete_response = client.delete(f"/tasks/{task_id}")
        assert delete_response.status_code == 200
        
        # 6. Проверка удаления
        get_deleted_response = client.get(f"/tasks/{task_id}")
        assert get_deleted_response.status_code == 404
    
    def test_create_multiple_tasks(self, client: TestClient):
        """Тест создания нескольких задач"""
        tasks_data = [
            {"title": f"Task {i}", "description": f"Desc {i}", "status": "created"}
            for i in range(5)
        ]
        
        created_tasks = []
        for task_data in tasks_data:
            response = client.post("/tasks/", json=task_data)
            assert response.status_code == 200
            created_tasks.append(response.json())
        
        # Проверяем, что все задачи созданы с разными ID
        task_ids = [task["id"] for task in created_tasks]
        assert len(set(task_ids)) == 5
        
        # Проверяем получение всех задач
        all_tasks_response = client.get("/tasks/")
        assert all_tasks_response.status_code == 200
        all_tasks = all_tasks_response.json()
        assert len(all_tasks) >= 5
    
    def test_invalid_task_data(self, client: TestClient):
        """Тест обработки некорректных данных"""
        # Пустой заголовок
        response = client.post("/tasks/", json={
            "title": "",
            "description": "Test",
            "status": "created"
        })
        assert response.status_code == 422
        
        # Неверный статус
        response = client.post("/tasks/", json={
            "title": "Test",
            "description": "Test",
            "status": "invalid_status"
        })
        assert response.status_code == 422
        
        # Отсутствующие обязательные поля
        response = client.post("/tasks/", json={
            "title": "Test"
        })
        assert response.status_code == 422
