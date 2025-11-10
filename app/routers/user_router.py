from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.crud import user_crud
from app.schemas.user_schemas import UserCreate, UserResponse, UserUpdate

router = APIRouter(prefix="/api/v1/auth", tags=["Auth"])


@router.post("/", response_model=UserResponse)
async def create_user(
    user: UserCreate,  # Dữ liệu body (username, email)
    db: AsyncSession = Depends(get_db),
):  # Lấy session DB từ dependency
    # Gọi hàm CRUD để thêm user
    return await user_crud.create_user(db, user)


#  READ - Lấy 1 user theo ID
@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: int,  # ID trong URL
    db: AsyncSession = Depends(get_db),
):  # Lấy session DB từ dependency
    user = await user_crud.get_user_by_id(db, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# READ - Lấy danh sách users
@router.get("/", response_model=list[UserResponse])
async def get_users(
    skip: int = 0,  # Bỏ qua bao nhiêu user đầu
    limit: int = 5,  # Số lượng user trả về mỗi trang (mặc định 5)
    db: AsyncSession = Depends(get_db),
):
    return await user_crud.get_users(db, skip=skip, limit=limit)


# UPDATE - Cập nhật user
@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,  # ID trong URL
    user: UserUpdate,  # Dữ liệu body (username, email)
    db: AsyncSession = Depends(get_db),  # Lấy session DB từ dependency
):
    updated_user = await user_crud.update_user(db, user_id, user)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    return updated_user


# DELETE - Xoá user


@router.delete("/{user_id}", response_model=UserResponse)
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)):
    deleted_user = await user_crud.delete_user(db, user_id)
    if not deleted_user:
        raise HTTPException(status_code=404, detail="User not found")
    return deleted_user
