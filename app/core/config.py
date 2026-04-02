from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    SECRET_KEY: str = "your-super-secret-key-change-this"
    ALGORITHM: str = "HS256"
    ACCESS_EXPIRE_MINUTES: int = 15
    REFRESH_EXPIRE_DAYS: int = 7

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
SECRET_KEY = settings.SECRET_KEY 
ALGORITHM = settings.ALGORITHM 
ACCESS_EXPIRE_MINUTES = settings.ACCESS_EXPIRE_MINUTES 
REFRESH_EXPIRE_DAYS = settings.REFRESH_EXPIRE_DAYS