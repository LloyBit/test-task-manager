from typing import List, Optional
from uuid import UUID
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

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
            print(f"Предупреждение: {e}")
        
        # Создаем подключение к SQLAlchemy
        self.engine = create_engine(connection_string)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    @contextmanager
    def get_db_session(self):
        """Контекстный менеджер для работы с сессией БД"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def create_task(self, task: Task) -> Task:
        with self.get_db_session() as db:
            # Создаем модель - UUID сгенерируется автоматически если не указан
            db_task = TaskModel(
                id=task.id,  # Если None, PostgreSQL сгенерирует UUID
                title=task.title,
                description=task.description,
                status=task.status
            )
            db.add(db_task)
            db.flush()  # Получаем ID без коммита
            db.refresh(db_task)
            
            # Возвращаем задачу с UUID (новым или переданным)
            return Task(
                id=db_task.id,
                title=db_task.title,
                description=db_task.description,
                status=db_task.status
            )
    
    def get_all_tasks(self) -> List[Task]:
        with self.get_db_session() as db:
            db_tasks = db.query(TaskModel).all()
            return [Task(
                id=task.id,
                title=task.title,
                description=task.description,
                status=task.status
            ) for task in db_tasks]
    
    def get_certain_task(self, task_id: UUID) -> Optional[Task]:
        with self.get_db_session() as db:
            db_task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
            if db_task:
                return Task(
                    id=db_task.id,
                    title=db_task.title,
                    description=db_task.description,
                    status=db_task.status
                )
            return None
    
    def update_task(self, task_id: UUID, task_update: TaskUpdate) -> Optional[Task]:
        with self.get_db_session() as db:
            db_task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
            if not db_task:
                return None
            
            update_data = task_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_task, field, value)
            
            db.flush()  # Применяем изменения без коммита
            db.refresh(db_task)
            
            return Task(
                id=db_task.id,
                title=db_task.title,
                description=db_task.description,
                status=db_task.status
            )
    
    def delete_task(self, task_id: UUID) -> bool:
        with self.get_db_session() as db:
            db_task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
            if db_task:
                db.delete(db_task)
                return True
            return False
