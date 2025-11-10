
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

# 👇 Đảm bảo các import này đúng với cấu trúc project của bạn
from app.auth.auth_router import get_current_user_dependency
from app.crud import user_crud  # CRUD operations của User

# Import các modules cần thiết
from app.database import get_db  # Dependency lấy DB Session
from app.models.user_model import User  # Model User (Cần có cột 'role' trong file này)
from app.schemas.user_schemas import UserResponse  # Schema trả về cho User


# ==========================================================
# 🛑 HÀM KIỂM TRA QUYỀN ADMIN (Sử dụng logic bạn cung cấp)
# ==========================================================
def check_admin_role(user: User):
    """Raise HTTPException 403 if the user is not an admin."""
    # Kiểm tra trường 'is_admin' (Boolean)
    is_admin = getattr(user, "is_admin", None)
    if is_admin is None:
        # Nếu không có 'is_admin', kiểm tra trường 'role' (String)
        role = getattr(user, "role", None)
        is_admin = role == "admin"
    # Ném lỗi 403 nếu không phải Admin
    if not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operation requires admin privileges.",
        )


# Định nghĩa Router
admin_router = APIRouter(prefix="/admin", tags=["Admin Operations (User Management)"])


# ==========================================================
# 🛑 ENDPOINT 1: LẤY DANH SÁCH TẤT CẢ USERS ĐÃ ĐĂNG KÝ
# LỆNH: GET /admin/users
# ==========================================================
@admin_router.get(
    "/users",
    # Trả về một List (danh sách) của UserResponse
    response_model=list[UserResponse], 
    status_code=status.HTTP_200_OK, 
    summary="[ADMIN] Lấy danh sách tất cả người dùng"
)
async def get_all_registered_users(
    db: AsyncSession = Depends(get_db),
    # Bảo vệ route: Đảm bảo người dùng đã login và có quyền Admin
    current_user: User = Depends(get_current_user_dependency),
    # Thêm Pagination
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000), 
):
    # --- Bước Authorization (Kiểm tra quyền Admin) ---
    check_admin_role(current_user)

    # --- Bước CRUD (Lấy tất cả User) ---
    users = await user_crud.get_users_all(db=db, skip=skip, limit=limit)

    return users


# ==========================================================
# ENDPOINT 2: TÌM KIẾM USERS (ADMIN)
# LỆNH: GET /admin/users/search/?keyword=...
# ==========================================================
@admin_router.get(
    "/users/search/",
    response_model=list[UserResponse],
    status_code=status.HTTP_200_OK,
    summary="[ADMIN] Tìm kiếm người dùng theo từ khóa"
)
async def admin_search_users(
    # 1. Dependency Lấy DB
    db: AsyncSession = Depends(get_db),
    # 2. Dependency Authentication & Authorization
    current_user: User = Depends(get_current_user_dependency),
    # 3. Query Parameter cho Filtering (Tìm kiếm)
    keyword: str = Query(
        ..., min_length=1, description="Từ khóa tìm kiếm (username/email)"
    ),
    # 4. Query Parameters cho Pagination
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
):
    # --- Bước Authorization (Kiểm tra quyền Admin) ---
    check_admin_role(current_user)

    # --- Bước CRUD (Tìm kiếm User) ---
    users = await user_crud.search_users(db=db, keyword=keyword, skip=skip, limit=limit)

    # --- Bước Response (Status Code 200 OK) ---
    return users