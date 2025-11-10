
from sqlalchemy import or_  # Import or_ cho điều kiện tìm kiếm OR
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

# ✅ Import các thành phần cần thiết
from app.core.security import get_password_hash  # Giả định import từ đây
from app.models.user_model import User
from app.schemas.user_schemas import UserCreate, UserUpdate


# ==========================================================
# 🛑 HÀM LẤY TẤT CẢ USERS (Dùng cho Admin Endpoint) 🛑
# ==========================================================
async def get_users_all(db: AsyncSession, skip: int = 0, limit: int = 100) -> list[User]:
    """Truy vấn tất cả người dùng với phân trang. Cần có trong admin_router."""
    result = await db.execute(
        select(User).offset(skip).limit(limit)
    )
    # Lệnh select(User) sẽ lấy tất cả các cột, bao gồm cả 'role' (sau khi sửa User model)
    return result.scalars().all()


# Read (Phần này được tối ưu và sắp xếp lại)
async def get_users(db: AsyncSession, skip: int = 0, limit: int = 5) -> list[User]:
    """Lấy danh sách người dùng có phân trang."""
    result = await db.execute(select(User).offset(skip).limit(limit))
    return result.scalars().all()


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    """Lấy người dùng bằng ID."""
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    """Lấy người dùng bằng email. Dùng cho việc kiểm tra email trùng lặp."""
    result = await db.execute(select(User).where(User.email == email))
    # Hàm này rất quan trọng cho Login, đảm bảo lấy đầy đủ cột.
    return result.scalar_one_or_none()


async def get_user_by_username_or_email(
    db: AsyncSession, identifier: str
) -> User | None:
    """Lấy người dùng bằng username hoặc email. Dùng cho Login."""
    result = await db.execute(
        select(User).where(or_(User.username == identifier, User.email == identifier))
    )
    return result.scalar_one_or_none()


# Search
async def search_users(db: AsyncSession, keyword: str, skip: int, limit: int) -> list[User]:
    """Tìm kiếm người dùng theo username hoặc email."""
    stmt = (
        select(User)
        .where(User.username.ilike(f"%{keyword}%") | User.email.ilike(f"%{keyword}%"))
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(stmt)
    return result.scalars().all()


# Create
async def create_user(db: AsyncSession, user_create: UserCreate) -> User:
    """Tạo người dùng mới và băm mật khẩu."""
    hashed_password = get_password_hash(user_create.password)

    new_user = User(
        username=user_create.username,
        email=user_create.email,
        password=hashed_password,
        # Nếu muốn tạo admin, bạn cần thêm logic check ở router:
        # role=user_create.role if user_create.role else "user" 
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user


# Update
async def update_user(db: AsyncSession, user_id: int, user_update: UserUpdate) -> User | None:
    """Cập nhật thông tin người dùng."""
    user = await get_user_by_id(db, user_id)
    if user:
        update_data = user_update.model_dump(exclude_unset=True)
        if "password" in update_data:
            # Băm mật khẩu nếu có cập nhật
            update_data["password"] = get_password_hash(update_data["password"])
            
        for key, value in update_data.items():
            setattr(user, key, value)
            
        await db.commit()
        await db.refresh(user)
    return user


# Delete
async def delete_user(db: AsyncSession, user_id: int) -> User | None:
    """Xóa người dùng bằng ID."""
    user = await get_user_by_id(db, user_id)
    if user:
        await db.delete(user)
        await db.commit()
    return user