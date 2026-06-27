"""Application configuration from environment variables."""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    database_url: str = "postgresql+asyncpg://user:password@localhost/coursehub"
    database_echo: bool = False
    
    jwt_secret: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    
    resend_api_key: str | None = None
    resend_from_email: str = "noreply@coursehub.example.com"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
