from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, model_validator

class Status(str, Enum):
    """Статусы задачи"""
    created = "created"
    in_progress = "in_progress"
    done = "done"
    
class Task(BaseModel):
    """Модель задачи с опциональным ID, если не указан, то будет сгенерирован новый UUID"""
    id: Optional[UUID] = None
    title: str = Field(..., min_length=1, description="Заголовок задачи")
    description: str = Field(..., min_length=1, description="Описание задачи")
    status: Status = Field(..., description="Статус задачи")
    
    @model_validator(mode='before')
    @classmethod
    def set_defaults(cls, values):
        if isinstance(values, dict) and values.get('id') is None:
            values['id'] = uuid4()
        return values
    
    @model_validator(mode='after')
    @classmethod
    def validate_fields(cls, obj):
        if not obj.title or not obj.title.strip():
            raise ValueError('Title cannot be empty')
        obj.title = obj.title.strip()
        
        if not obj.description or not obj.description.strip():
            raise ValueError('Description cannot be empty')
        obj.description = obj.description.strip()
        
        return obj

class TaskUpdate(BaseModel):
    """Модель для обновления задачи — все поля опциональны"""
    title: Optional[str] = Field(None, min_length=1)
    description: Optional[str] = Field(None, min_length=1)
    status: Optional[Status] = None
    
    @model_validator(mode='after')
    @classmethod
    def validate_fields(cls, obj):
        if obj.title is not None and (not obj.title or not obj.title.strip()):
            raise ValueError('Title cannot be empty')
        if obj.title:
            obj.title = obj.title.strip()
        
        if obj.description is not None and (not obj.description or not obj.description.strip()):
            raise ValueError('Description cannot be empty')
        if obj.description:
            obj.description = obj.description.strip()
        
        return obj