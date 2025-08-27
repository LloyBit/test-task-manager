from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from app.config import settings
from app.schemas import Task, TaskUpdate

class DatabaseInterface(ABC):
    """Абстрактный интерфейс для работы с базой данных"""
    
    @abstractmethod
    def create_task(self, task: Task) -> Task:
        pass
    
    @abstractmethod
    def get_all_tasks(self) -> List[Task]:
        pass
    
    @abstractmethod
    def get_certain_task(self, task_id: UUID) -> Optional[Task]:
        pass
    
    @abstractmethod
    def update_task(self, task_id: UUID, task_update: TaskUpdate) -> Optional[Task]:
        pass
    
    @abstractmethod
    def delete_task(self, task_id: UUID) -> bool:
        pass

class DatabaseFactory:
    """Простая фабрика для создания базы данных"""
    @staticmethod
    def create_database(db_type: str = "redis"):
        # Ленивые импорты чтобы избежать циклических зависимостей
        if db_type.lower() == "postgres":
            from app.db.postgres import PostgreSQLDatabase
            return PostgreSQLDatabase(settings.postgres_db_url)
        else:
            from app.db.redis import RedisDatabase
            return RedisDatabase.from_url(settings.redis_db_url)

# Глобальный экземпляр базы данных
_database: DatabaseInterface = None

def get_database() -> DatabaseInterface:
    global _database
    return _database

def set_database_type(db_type: str):
    global _database
    _database = DatabaseFactory.create_database(db_type)
