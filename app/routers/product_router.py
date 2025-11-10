from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.crud import product_crud
from app.schemas.product_schemas import ProductCreate, ProductResponse, ProductUpdate

router = APIRouter(prefix="/products", tags=["Products"])


# CREATE - Create a new product
@router.post("/", response_model=ProductResponse)
async def create_product(product: ProductCreate, db: AsyncSession = Depends(get_db)):
    return await product_crud.create_product(db, product)


# READ - Get a product by ID
@router.get("/{product_id}", response_model=ProductResponse)
async def get_product_by_id(product_id: int, db: AsyncSession = Depends(get_db)):
    product = await product_crud.get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


# READ - Get all products
@router.get("/", response_model=list[ProductResponse])
async def get_products(
    skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)
):
    return await product_crud.get_products(db, skip=skip, limit=limit)


# UPDATE - Update a product
@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int, product_update: ProductUpdate, db: AsyncSession = Depends(get_db)
):
    product = await product_crud.update_product(db, product_id, product_update)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


# DELETE - Delete a product
@router.delete("/{product_id}")
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)):
    success = await product_crud.delete_product(db, product_id)
    if not success:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted successfully"}


# SEARCH - Get products by prodcut/name
@router.get(
    "/search/products/by-name/{product_name}", response_model=list[ProductResponse]
)
async def seacrh_products_by_name(
    product_name: str,
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
):
    return await product_crud.search_products_by_name(
        db, product_name, skip=skip, limit=limit
    )
