from passlib.context import CryptContext

# Thiết lập context để mã hóa mật khẩu
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Mã hóa mật khẩu sử dụng bcrypt.

    Args:
        password: Mật khẩu dạng text thường

    Returns:
        Mật khẩu đã được mã hóa
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Xác minh mật khẩu với mật khẩu đã mã hóa.

    Args:
        plain_password: Mật khẩu dạng text thường cần kiểm tra
        hashed_password: Mật khẩu đã mã hóa để so sánh

    Returns:
        True nếu mật khẩu khớp, False nếu không khớp
    """
    return pwd_context.verify(plain_password, hashed_password)
