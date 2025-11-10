from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database Configuration
    # Trong app/core/config.py
    DATABASE_URL: str = "postgresql+asyncpg://postgres:123456789@127.0.0.1:5432/mydb"
    # JWT Configuration
    SECRET_KEY: str = "FKHSAKDJHFKJH234234234JHFKJH23423423"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Application Configuration
    APP_NAME: str = "FastAPI App"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # CORS Configuration
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:8080,http://127.0.0.1:3000,http://127.0.0.1:8000"

    # Database Settings
    DB_ECHO: bool = False
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 10

    # Security Settings
    BCRYPT_ROUNDS: int = 12

    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    RELOAD: bool = True

    # Environment
    ENVIRONMENT: str = "development"

    # Logging
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"


settings = Settings()
