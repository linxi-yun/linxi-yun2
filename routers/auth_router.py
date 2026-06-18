from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from schemas import UserCreate, UserRead, Token
from service.user_service import UserService
from dependencies import get_user_service
from security import create_access_token

router = APIRouter(prefix="/yun/v1",tags=["认证"])



@router.post("/register", response_model=UserRead, status_code=201, operation_id="auth_register")
async def register(user_in: UserCreate, service: UserService = Depends(get_user_service), session: AsyncSession = Depends(get_db)):
    try:
        user = await service.register(session, user_in.username, user_in.password)
        await session.commit()
        return user
    except ValueError as e:
        await session.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/token", response_model=Token, operation_id="auth_login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    service: UserService = Depends(get_user_service),
    session: AsyncSession = Depends(get_db)
):
    try:
        user = await service.authenticate(session, form_data.username, form_data.password)
        token = create_access_token(user.id)
        return Token(access_token=token)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
