from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from service.member_service import MemberService
from repository.member_repository import MemberRepository
from schemas import MemberCreate, MemberUpdate, MemberRead

router = APIRouter(prefix="/yun/v1/members", tags=["会员管理"])

def get_member_service(session: AsyncSession = Depends(get_db)):
    return MemberService(MemberRepository())

@router.post("/", response_model=MemberRead, status_code=201)
async def create_member(
    member_in: MemberCreate,
    service: MemberService = Depends(get_member_service),
    session: AsyncSession = Depends(get_db)
):
    try:
        member = await service.create_member(session, member_in.name, member_in.phone, member_in.initial_balance)
        await session.commit()
        return member
    except ValueError as e:
        await session.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{member_id}", response_model=MemberRead)
async def get_member(member_id: int, service: MemberService = Depends(get_member_service), session: AsyncSession = Depends(get_db)):
    try:
        return await service.get_member(session, member_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
@router.get("/", response_model=list[MemberRead])
async def list_members(
    page: int = 1,
    page_size: int = 10,
    phone: str = None,
    service: MemberService = Depends(get_member_service),
    session: AsyncSession = Depends(get_db)
):
    return await service.list_members(session, page=page, page_size=page_size, phone=phone)

@router.put("/{member_id}", response_model=MemberRead)
async def update_member(
    member_id: int,
    member_in: MemberUpdate,
    service: MemberService = Depends(get_member_service),
    session: AsyncSession = Depends(get_db)
):
    data = member_in.model_dump(exclude_unset=True)
    try:
        result = await service.update_member(session, member_id, data)
        await session.commit()
        return result
    except ValueError as e:
        await session.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{member_id}", response_model=MemberRead)
async def delete_member(
    member_id: int,
    service: MemberService = Depends(get_member_service),
    session: AsyncSession = Depends(get_db)
):
    try:
        result = await service.delete_member(session, member_id)
        await session.commit()
        return result
    except ValueError as e:
        await session.rollback()
        raise HTTPException(status_code=400, detail=str(e))