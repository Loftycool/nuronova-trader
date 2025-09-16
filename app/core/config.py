import os
from pydantic import BaseModel

class Settings(BaseModel):
    PROJECT_NAME: str = "NuroNova Trader API"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-this-secret")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    ALGORITHM: str = "HS256"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./nuronova.db")

settings = Settings()
