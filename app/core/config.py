from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "tele-ticketing-backend"
    SERVER_PORT: int = 3000
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str
    DB_ECHO: bool = True
    
    # JWT
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MS: int = 86400000  # 24 hours in milliseconds
    
    # AI/LLM
    GEMINI_API_KEY: Optional[str] = None
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "app.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
