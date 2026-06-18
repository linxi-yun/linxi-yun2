from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from schemas import UserCreate, UserRead, UserWithRoles
from service.user_service import UserService
from dependencies import get_user_service
from security import get_current_user

from models import User
from typing import List

router = APIRouter(prefix="/yun/v1/users", tags=["用户管理"])


@router.get("/me", response_model=UserRead, operation_id="user_me")
async def read_me(current_user = Depends(get_current_user)):
    return current_user

@router.get("/{user_id}", response_model=UserRead, operation_id="user_get_by_id")
async def get_user(user_id: int, session: AsyncSession = Depends(get_db), service: UserService = Depends(get_user_service)):
    try:
        return await service.get_user_id(session, user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/", response_model=List[UserRead], operation_id="user_list")
async def list_users(page: int = 1, page_size: int = 10, service: UserService = Depends(get_user_service), session: AsyncSession = Depends(get_db)):
    return await service.list_users(session, page=page, page_size=page_size)

@router.put("/{user_id}", response_model=UserRead, operation_id="user_update")
async def update_user(user_id: int, user_in: UserCreate, 
                      session: AsyncSession = Depends(get_db), 
                      current_user = Depends(get_current_user),
                      service: UserService = Depends(get_user_service)):
    try:
        user = await service.list_update_user(session, user_id, user_in)
        await session.commit()
        return user
    except ValueError as e:
        await session.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{user_id}", response_model=UserRead, operation_id="user_delete")
async def delete_user(user_id: int, 
                      session: AsyncSession = Depends(get_db), 
                      current_user = Depends(get_current_user),
                      service: UserService = Depends(get_user_service)):
    try:
        user = await service.user_delete(session, user_id)
        await session.commit()
        return user
    except ValueError as e:
        await session.rollback()
        raise HTTPException(status_code=400, detail=str(e))

    
