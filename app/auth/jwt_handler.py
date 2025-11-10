from datetime import datetime, timedelta

from jose import JWTError, jwt

SECRET_KEY = "FKHSAKDJHFKJH234234234JHFKJH23423423"
ALGORITHM = "HS256"
accsess_token_expire_time = 30


def create_access_token(data: dict):
    to_encode = data.copy()  # sao chép dữ liệu để mã hóa
    expire = datetime.utcnow() + timedelta(
        minutes=accsess_token_expire_time
    )  # thời gian hết hạn
    to_encode.update({"exp": expire})  # thêm thời gian hết hạn vào dữ liệu
    encode_jwt = jwt.encode(
        to_encode, SECRET_KEY, algorithm=ALGORITHM
    )  # mã hóa dữ liệu
    return encode_jwt  # trả về token đã mã hóa


# verify token
# hàm giải mã token 
def verify_access_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])  # giải mã token
        return payload  # trả về dữ liệu đã giải mã
    except JWTError:
        print("⚠️  Token không hợp lệ hoặc đã hết hạn.")
        return None  # trả về None nếu giải mã thất bại
