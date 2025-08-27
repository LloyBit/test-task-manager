from typing import List
from uuid import UUID

from fastapi import APIRouter, HTTPException

from app.db.base import get_database
from app.schemas import Task, TaskUpdate

router = APIRouter(prefix="/tasks")

@router.post("/", response_model=Task)
def create_task(task: Task):
    db = get_database()
    return db.create_task(task)

@router.get("/", response_model=List[Task])
def get_all_tasks():
    db = get_database()
    return db.get_all_tasks()

@router.get("/{task_id}", response_model=Task)
def get_certain_task(task_id: UUID):
    db = get_database()
    task = db.get_certain_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.patch("/{task_id}", response_model=Task)
def update_task(task_id: UUID, task_update: TaskUpdate):
    db = get_database()
    task = db.update_task(task_id, task_update)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.delete("/{task_id}")
def delete_task(task_id: UUID):
    db = get_database()
    success = db.delete_task(task_id)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task deleted successfully"}

