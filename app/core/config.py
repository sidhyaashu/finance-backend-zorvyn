from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator, AnyHttpUrl
from typing import List, Union

class Settings(BaseSettings):
    ENVIRONMENT: str = "local"
    SECRET_KEY: str = "your-super-secret-key-change-this"
    ALGORITHM: str = "HS256"
    ACCESS_EXPIRE_MINUTES: int = 15
    REFRESH_EXPIRE_DAYS: int = 7

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        return v

    # DB & Cache
    DATABASE_URL: str = "postgresql://postgres:postgres@db:5432/finance"
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
SECRET_KEY = settings.SECRET_KEY 
ALGORITHM = settings.ALGORITHM 
ACCESS_EXPIRE_MINUTES = settings.ACCESS_EXPIRE_MINUTES 
REFRESH_EXPIRE_DAYS = settings.REFRESH_EXPIRE_DAYS
DATABASE_URL = settings.DATABASE_URL
REDIS_HOST = settings.REDIS_HOST
REDIS_PORT = settings.REDIS_PORT
CORS_ORIGINS = settings.BACKEND_CORS_ORIGINS
CORS_ORIGINS = settings.BACKEND_CORS_ORIGINS