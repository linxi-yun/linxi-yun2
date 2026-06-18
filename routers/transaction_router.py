from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from service.transaction_service import TransactionService
from repository.transaction_repository import TransactionRepository
from schemas import TransactionCreate, TransactionRead

router = APIRouter(prefix="/yun/v1/transactions", tags=["消费记录"])

def get_transaction_service(session: AsyncSession = Depends(get_db)):
    return TransactionService(TransactionRepository())

@router.post("/", response_model=TransactionRead, status_code=201)
async def create_transaction(
    transaction_in: TransactionCreate,
    service: TransactionService = Depends(get_transaction_service),
    session: AsyncSession = Depends(get_db)
):
    try:
        transaction = await service.create_transaction(session, transaction_in.member_id, transaction_in.type, transaction_in.amount, transaction_in.description)
        await session.commit()
        return transaction
    except ValueError as e:
        await session.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{transaction_id}", response_model=TransactionRead)
async def get_transaction(
    transaction_id: int,
    service: TransactionService = Depends(get_transaction_service),
    session: AsyncSession = Depends(get_db)
):
    try:
        return await service.get_transaction(session, transaction_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/", response_model=list[TransactionRead])
async def list_transactions(
    member_id: int = None,
    page: int = 1,
    page_size: int = 10,
    service: TransactionService = Depends(get_transaction_service),
    session: AsyncSession = Depends(get_db)
):
    return await service.list_transactions(session, member_id=member_id, page=page, page_size=page_size)

@router.delete("/{transaction_id}", response_model=TransactionRead)
async def delete_transaction(
    transaction_id: int,
    service: TransactionService = Depends(get_transaction_service),
    session: AsyncSession = Depends(get_db)
):
    try:
        result = await service.delete_transaction(session, transaction_id)
        await session.commit()
        return result
    except ValueError as e:
        await session.rollback()
        raise HTTPException(status_code=400, detail=str(e))