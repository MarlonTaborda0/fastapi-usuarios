from fastapi import HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from modules.tasks.task_schema import TaskCreate, TaskStatus
from core.logger import logger

class TaskService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create_task(self, task_data: TaskCreate) -> dict:
        logger.info(f"SQL Nativo: Creando tarea nueva")
        
        # Verificar que el usuario responsable existe
        user_check = await self.db.execute(text("SELECT id FROM users WHERE id = :user_id;"), {"user_id": task_data.responsable_id})
        if not user_check.first():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El usuario responsable no existe.")

        # Por defecto, el estado es 'Pendiente'
        query = text("""
            INSERT INTO tasks (nombre, descripcion, fecha_vencimiento, responsable_id, estado) 
            VALUES (:nombre, :descripcion, :fecha_vencimiento, :responsable_id, :estado) 
            RETURNING id, nombre, descripcion, fecha_vencimiento, responsable_id, estado;
        """)
        try:
            result = await self.db.execute(query, {
                "nombre": task_data.nombre,
                "descripcion": task_data.descripcion,
                "fecha_vencimiento": task_data.fecha_vencimiento,
                "responsable_id": task_data.responsable_id,
                "estado": TaskStatus.pendiente.value
            })
            await self.db.commit()
            return dict(result.mappings().first())
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error al guardar tarea: {str(e)}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Error al crear la tarea.")

    async def update_task_status(self, task_id: int, new_status: TaskStatus) -> dict:
        logger.info(f"SQL Nativo: Actualizando estado de la tarea {task_id}")
        
        query = text("UPDATE tasks SET estado = :estado WHERE id = :id RETURNING id, nombre, descripcion, fecha_vencimiento, responsable_id, estado;")
        result = await self.db.execute(query, {"estado": new_status.value, "id": task_id})
        updated_task = result.mappings().first()
        
        if not updated_task:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tarea no encontrada.")
            
        await self.db.commit()
        return dict(updated_task)

    async def get_all_tasks(self) -> list[dict]:
        logger.info("SQL Nativo: Consultando todas las tareas con su responsable.")
        query = text("""
            SELECT t.id, t.nombre, t.descripcion, t.fecha_vencimiento, t.estado, t.responsable_id, u.username as responsable_nombre
            FROM tasks t
            LEFT JOIN users u ON t.responsable_id = u.id
            ORDER BY t.id ASC;
        """)
        result = await self.db.execute(query)
        return [dict(row) for row in result.mappings().all()]

    async def get_tasks_by_user(self, user_id: int) -> list[dict]:
        logger.info(f"SQL Nativo: Consultando tareas del usuario {user_id}")
        query = text("""
            SELECT id, nombre, descripcion, fecha_vencimiento, estado, responsable_id 
            FROM tasks 
            WHERE responsable_id = :user_id 
            ORDER BY id ASC;
        """)
        result = await self.db.execute(query, {"user_id": user_id})
        return [dict(row) for row in result.mappings().all()]
