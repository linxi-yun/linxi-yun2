from models import Product
from repository.product_repository import ProductRepository
from sqlalchemy.ext.asyncio import AsyncSession
from core.logger import root_logger

class ProductService:
    def __init__(self, product_repo: ProductRepository):
        self.product_repo = product_repo

    async def create_product(self, session: AsyncSession, name: str, price: float, stock: int = 0) -> Product:
        existing = await self.product_repo.get_by_name(session, name)
        if existing:
            root_logger.error(f"商品名称已存在：{existing}")
            raise ValueError("商品名称已存在")
        product = Product(name=name, price=price, stock=stock)
        await self.product_repo.create(session, product)
        return product

    async def get_product(self, session: AsyncSession, product_id: int) -> Product:
        product = await self.product_repo.get_by_id(session, product_id)
        if not product:
            root_logger.error(f"商品不存在：{product}")
            raise ValueError("商品不存在")
        return product

    async def list_products(self, session: AsyncSession, page: int = 1, page_size: int = 10):
        skip = (page - 1) * page_size
        return await self.product_repo.list(session, skip=skip, limit=page_size)

    async def update_product(self, session: AsyncSession, product_id: int, data: dict):
        if not data:
            root_logger.error(f"没有要更新的字段")
            raise ValueError("没有要更新的字段")
        
        product = await self.product_repo.get_by_id(session, product_id)
        if not product:
            root_logger.error(f"商品不存在")
            raise ValueError("商品不存在")
        
        # ✅ 如果传了新名字，检查是否和别的商品重名（排除自己）
        if "name" in data and data["name"] != product.name:
            existing = await self.product_repo.get_by_name(session, data["name"])
            if existing:
                root_logger.error(f"商品名称已存在：{existing}")
                raise ValueError("商品名称已存在")
        
        for key, value in data.items():
            setattr(product, key, value)
        
        await self.product_repo.update(session, product)
        return product

    async def delete_product(self, session: AsyncSession, product_id: int):
        product = await self.product_repo.get_by_id(session, product_id)
        if not product:
            root_logger.error(f"商品不存在：{product}")
            raise ValueError("商品不存在")
        await self.product_repo.delete(session, product_id)
        return product