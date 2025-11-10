# File: app/middleware/auth_middleware.py (Phiên bản TỐI ƯU)

from fastapi import HTTPException, Request
from fastapi.security import HTTPBearer

from app.auth.jwt_handler import verify_access_token

security = HTTPBearer()

# Danh sách TẤT CẢ các đường dẫn công khai (không cần token)
PUBLIC_PATHS = {
    "/",
    "/auth/register",
    "/auth/login",
    "/api/v1/auth/register", 
    "/api/v1/auth/login", 
    "/openapi.json",
    # Các route GET sản phẩm công khai
    "/products/",
}

# Các tiền tố luôn công khai (Static, Docs, Redoc)
PUBLIC_PREFIXES = (
    "/static/",
    "/docs",
    "/redoc",
    "/favicon.ico",
    "/.well-known",
)


async def verify_token_middleware(request: Request, call_next):
    if request.method == "OPTIONS":
        return await call_next(request) # Luôn cho phép OPTIONS
        
    public_paths = {
        "/",
        "/auth/register",
        "/auth/login",
        "/api/v1/auth/register",
        "/api/v1/auth/login",
        "/openapi.json",
        "/docs",
        "/redoc",
    }

    always_public_prefixes = [
        "/static/", # Chỉ giữ static
        "/favicon.ico",
        "/.well-known",
    ]

    path = request.url.path

    # Exact match or prefix match for public resources
    if (
        path in public_paths
        or any(path.startswith(prefix) for prefix in always_public_prefixes)
        # BƯỚC QUAN TRỌNG: Cho phép TẤT CẢ GET request đến /products và /search/product
        or (path.startswith("/products") and request.method == "GET")
        or (path.startswith("/search/product") and request.method == "GET")
    ):
        return await call_next(request)

    # BƯỚC 4: Yêu cầu Authorization cho mọi thứ còn lại (Admin Routes, POST/PUT/DELETE)
    authorization_header = request.headers.get("Authorization")
    if not authorization_header:
        # Lỗi 401: Không có header
        raise HTTPException(status_code=401, detail="Authorization header missing")

    if not authorization_header.startswith("Bearer "):
        # Lỗi 401: Format header sai
        raise HTTPException(status_code=401, detail="Invalid authorization header format")

    token = authorization_header.split(" ")[1]
    payload = verify_access_token(token)
    if payload is None:
        # Lỗi 401: Token hết hạn/không hợp lệ
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    response = await call_next(request)
    return response