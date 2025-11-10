from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.product_model import Product
from app.schemas.product_schemas import ProductCreate, ProductUpdate


# Create
async def create_product(db: AsyncSession, product_create: ProductCreate) -> Product:
    new_product = Product(
        name=product_create.name,
        description=product_create.description,
        price=product_create.price,
    )
    db.add(new_product)
    await db.commit()
    await db.refresh(new_product)
    return new_product


# Read by ID
async def get_product_by_id(db: AsyncSession, product_id: int) -> Product:
    result = await db.execute(select(Product).where(Product.id == product_id))
    return result.scalar_one_or_none()


# Read all
async def get_products(db: AsyncSession, skip: int = 0, limit: int = 100):
    result = await db.execute(select(Product).offset(skip).limit(limit))
    return result.scalars().all()


# Update
async def update_product(
    db: AsyncSession, product_id: int, product_update: ProductUpdate
) -> Product:
    product = await get_product_by_id(db, product_id)
    if product:
        product.name = product_update.name
        product.description = product_update.description
        product.price = product_update.price
        await db.commit()
        await db.refresh(product)
    return product


# Delete
async def delete_product(db: AsyncSession, product_id: int) -> bool:
    product = await get_product_by_id(db, product_id)
    if product:
        await db.delete(product)
        await db.commit()
        return True
    return False


# Search products by name
async def search_products_by_name(
    db: AsyncSession, keyword: str, skip: int = 0, limit: int = 10
):
    # Tìm sản phẩm có tên chứa keyword (không phân biệt hoa thường)
    result = await db.execute(
        select(Product)
        .where(Product.name.ilike(f"%{keyword}%"))
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()
