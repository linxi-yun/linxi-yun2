from fastapi import Depends, HTTPException
from models import User
from security import get_current_user

from service.user_service import UserService
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from repository.user_repository import UserRepository

def get_user_service(session: AsyncSession = Depends(get_db)):
    user_repo = UserRepository()
    return UserService(user_repo)