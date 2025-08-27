import json
from typing import List, Optional
from uuid import UUID

import redis

from app.db.base import DatabaseInterface
from app.schemas import Task, TaskUpdate

class RedisDatabase(DatabaseInterface):
    """Реализация для работы с Redis"""
    
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0):
        self.redis_client = redis.Redis(host=host, port=port, db=db, decode_responses=True)
        self.key_prefix = "task:"
    
    @classmethod
    def from_url(cls, redis_url: str):
        """
        Создает экземпляр Redis из URL
        
        Поддерживаемые форматы:
        - redis://localhost:6379/0
        - redis://localhost:6379
        - localhost:6379/0
        - localhost:6379
        """
        # Убираем протокол если есть
        if redis_url.startswith("redis://"):
            redis_url = redis_url.replace("redis://", "")
        
        # Парсим URL
        if "/" in redis_url:
            host_port, db_str = redis_url.split("/", 1)
            try:
                db = int(db_str)
            except ValueError:
                db = 0
        else:
            host_port = redis_url
            db = 0
        
        # Парсим хост и порт
        if ":" in host_port:
            host, port_str = host_port.split(":", 1)
            try:
                port = int(port_str)
            except ValueError:
                port = 6379
        else:
            host = host_port
            port = 6379
        
        return cls(host=host, port=port, db=db)
    
    def create_task(self, task: Task) -> Task:
        task_key = f"{self.key_prefix}{task.id}"
        self.redis_client.set(task_key, task.model_dump_json())
        return task
    
    def get_all_tasks(self) -> List[Task]:
        tasks = []
        for key in self.redis_client.keys(f"{self.key_prefix}*"):
            task_json = self.redis_client.get(key)
            if task_json:
                print(f"DEBUG: Получена строка из Redis: {task_json[:100]}...")  
                try:
                    task_dict = json.loads(task_json)
                    print(f"DEBUG: Парсинг в словарь: {task_dict}")
                    tasks.append(Task(**task_dict))
                except (json.JSONDecodeError, TypeError) as e:
                    print(f"Ошибка парсинга задачи из Redis: {e}")
                    continue
        return sorted(tasks, key=lambda x: x.id)
    
    def get_certain_task(self, task_id: UUID) -> Optional[Task]:
        task_key = f"{self.key_prefix}{task_id}"
        task_json = self.redis_client.get(task_key)
        if task_json:
            try:
                # Парсим JSON строку в словарь
                task_dict = json.loads(task_json)
                return Task(**task_dict)
            except (json.JSONDecodeError, TypeError) as e:
                print(f"Ошибка парсинга задачи из Redis: {e}")
                return None
        return None
    
    def update_task(self, task_id: UUID, task_update: TaskUpdate) -> Optional[Task]:
        task_key = f"{self.key_prefix}{task_id}"
        task_json = self.redis_client.get(task_key)
        if not task_json:
            return None
        
        try:
            # Парсим JSON строку в словарь
            task_dict = json.loads(task_json)
            current_task = Task(**task_dict)
            
            update_data = task_update.model_dump(exclude_unset=True)
            
            for field, value in update_data.items():
                setattr(current_task, field, value)
            
            # Сохраняем обновленную задачу
            self.redis_client.set(task_key, current_task.model_dump_json())
            return current_task
        except (json.JSONDecodeError, TypeError) as e:
            print(f"Ошибка обновления задачи в Redis: {e}")
            return None
    
    def delete_task(self, task_id: UUID) -> bool:
        task_key = f"{self.key_prefix}{task_id}"
        return bool(self.redis_client.delete(task_key))
