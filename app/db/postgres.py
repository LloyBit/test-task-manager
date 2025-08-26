from typing import List, Optional
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from uuid import UUID

from app.db.base import DatabaseInterface
from app.db.init_postgres_db import init_db
from app.db.models import TaskModel
from app.schemas import Task, TaskUpdate

class PostgreSQLDatabase(DatabaseInterface):
    """Реализация для работы с PostgreSQL"""
    
    def __init__(self, connection_string: str):
        # Инициализируем БД и таблицы
        try:
            init_db()
        except Exception as e:
            print(f"⚠️ Предупреждение: {e}")
        
        # Создаем подключение к SQLAlchemy
        self.engine = create_engine(connection_string)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def _get_db(self) -> Session:
        return self.SessionLocal()
    
    def create_task(self, task: Task) -> Task:
        db = self._get_db()
        try:
            # Создаем модель - UUID сгенерируется автоматически если не указан
            db_task = TaskModel(
                id=task.id,  # Если None, PostgreSQL сгенерирует UUID
                title=task.title,
                description=task.description,
                status=task.status
            )
            db.add(db_task)
            db.commit()
            db.refresh(db_task)
            
            # Возвращаем задачу с UUID (новым или переданным)
            return Task(
                id=db_task.id,
                title=db_task.title,
                description=db_task.description,
                status=db_task.status
            )
        finally:
            db.close()
    
    def get_all_tasks(self) -> List[Task]:
        db = self._get_db()
        try:
            db_tasks = db.query(TaskModel).all()
            return [Task(
                id=task.id,
                title=task.title,
                description=task.description,
                status=task.status
            ) for task in db_tasks]
        finally:
            db.close()
    
    def get_certain_task(self, task_id: UUID) -> Optional[Task]:
        db = self._get_db()
        try:
            db_task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
            if db_task:
                return Task(
                    id=db_task.id,
                    title=db_task.title,
                    description=db_task.description,
                    status=db_task.status
                )
            return None
        finally:
            db.close()
    
    def update_task(self, task_id: UUID, task_update: TaskUpdate) -> Optional[Task]:
        db = self._get_db()
        try:
            db_task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
            if not db_task:
                return None
            
            update_data = task_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_task, field, value)
            
            db.commit()
            db.refresh(db_task)
            
            return Task(
                id=db_task.id,
                title=db_task.title,
                description=db_task.description,
                status=db_task.status
            )
        finally:
            db.close()
    
    def delete_task(self, task_id: UUID) -> bool:
        db = self._get_db()
        try:
            db_task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
            if db_task:
                db.delete(db_task)
                db.commit()
                return True
            return False
        finally:
            db.close()
