from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from service.product_service import ProductService
from repository.product_repository import ProductRepository
from schemas import ProductCreate, ProductUpdate, ProductRead

router = APIRouter(prefix="/yun/v1/products", tags=["商品管理"])

def get_product_service(session: AsyncSession = Depends(get_db)):
    return ProductService(ProductRepository())

@router.post("/", response_model=ProductRead, status_code=201)
async def create_product(
    product_in: ProductCreate,
    service: ProductService = Depends(get_product_service),
    session: AsyncSession = Depends(get_db)
):
    try:
        product = await service.create_product(session, product_in.name, product_in.price, product_in.stock)
        await session.commit()
        return product
    except ValueError as e:
        await session.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{product_id}", response_model=ProductRead)
async def get_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
    session: AsyncSession = Depends(get_db)
):
    try:
        return await service.get_product(session, product_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/", response_model=list[ProductRead])
async def list_products(
    page: int = 1,
    page_size: int = 10,
    service: ProductService = Depends(get_product_service),
    session: AsyncSession = Depends(get_db)
):
    return await service.list_products(session, page=page, page_size=page_size)

@router.put("/{product_id}", response_model=ProductRead)
async def update_product(
    product_id: int,
    product_in: ProductUpdate,
    service: ProductService = Depends(get_product_service),
    session: AsyncSession = Depends(get_db)
):
    data = product_in.model_dump(exclude_unset=True)
    try:
        result = await service.update_product(session, product_id, data)
        await session.commit()
        return result
    except ValueError as e:
        await session.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{product_id}", response_model=ProductRead)
async def delete_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
    session: AsyncSession = Depends(get_db)
):
    try:
        result = await service.delete_product(session, product_id)
        await session.commit()
        return result
    except ValueError as e:
        await session.rollback()
        raise HTTPException(status_code=400, detail=str(e))