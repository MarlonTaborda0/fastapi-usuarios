from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from modules.tasks.task_schema import TaskCreate, TaskUpdateStatus, TaskResponse
from modules.tasks.task_service import TaskService

router = APIRouter(prefix="/tasks", tags=["Tareas"])

@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_new_task(task_data: TaskCreate, db: AsyncSession = Depends(get_db)):
    service = TaskService(db)
    return await service.create_task(task_data)

@router.put("/{task_id}/status", status_code=status.HTTP_200_OK)
async def update_status(task_id: int, status_update: TaskUpdateStatus, db: AsyncSession = Depends(get_db)):
    service = TaskService(db)
    return await service.update_task_status(task_id, status_update.estado)

@router.get("/", status_code=status.HTTP_200_OK)
async def get_all_tasks(db: AsyncSession = Depends(get_db)):
    service = TaskService(db)
    return await service.get_all_tasks()

@router.get("/user/{user_id}", status_code=status.HTTP_200_OK)
async def get_user_tasks(user_id: int, db: AsyncSession = Depends(get_db)):
    service = TaskService(db)
    return await service.get_tasks_by_user(user_id)
