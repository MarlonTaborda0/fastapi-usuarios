from pydantic import BaseModel, Field
from datetime import date
from enum import Enum

class TaskStatus(str, Enum):
    pendiente = "Pendiente"
    en_progreso = "En progreso"
    finalizada = "Finalizada"
    eliminada = "Eliminada"

class TaskCreate(BaseModel):
    nombre: str = Field(..., description="Nombre de la tarea")
    descripcion: str = Field(..., description="Descripción de la tarea")
    fecha_vencimiento: date = Field(..., description="Fecha de vencimiento (YYYY-MM-DD)")
    responsable_id: int = Field(..., description="ID del usuario responsable")

class TaskUpdateStatus(BaseModel):
    estado: TaskStatus = Field(..., description="Nuevo estado de la tarea")

class TaskResponse(BaseModel):
    id: int
    nombre: str
    descripcion: str
    fecha_vencimiento: date
    responsable_id: int
    estado: str
