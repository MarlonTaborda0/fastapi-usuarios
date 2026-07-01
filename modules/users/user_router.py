from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from core.security import get_current_user
from modules.users.user_schema import UserCreate, UserResponse, UserUpdate
from modules.users.user_service import UserService

router = APIRouter(prefix="/users", tags=["Usuarios"])

@router.get("/all-users", response_model=list[UserResponse], status_code=status.HTTP_200_OK)
async def read_users(db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    return await service.get_all_users()

@router.post("/create-user", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def add_user(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    return await service.create_user(user_in)

@router.put("/{user_id}", response_model=UserResponse, status_code=status.HTTP_200_OK)
async def update_existing_user(
    user_id: int, 
    user_data: UserUpdate, 
    db: AsyncSession = Depends(get_db), 
    current_user: dict = Depends(get_current_user)
):
    """
    Endpoint Protegido por Token y RBAC:
    - Admin: Modifica a cualquier usuario sin restricciones.
    - Aprendiz: Solo puede modificarse a sí mismo (restringido en capa de servicios).
    """
    service = UserService(db)
    return await service.update_user(user_id, user_data, current_user)