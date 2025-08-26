from typing import Optional
from pydantic import BaseModel
from enum import Enum
from uuid import UUID, uuid4

class Status(str, Enum):
    """Статусы задачи"""
    created = "created"
    in_progress = "in_progress"
    done = "done"
    
class Task(BaseModel):
    """Модель задачи с опциональным ID, если не указан, то будет сгенерирован новый UUID"""
    id: Optional[UUID] = None  # ID опциональный
    title: str
    description: str
    status: Status
    
    def __init__(self, **data):
        # Если ID не указан, генерируем новый UUID
        if 'id' not in data or data['id'] is None:
            data['id'] = uuid4()
        super().__init__(**data)

class TaskUpdate(BaseModel):
    """Модель для обновления задачи — все поля опциональны"""
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[Status] = None
