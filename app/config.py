import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Reddit API Credentials (defaults to empty strings for offline/mock mode)
    REDDIT_CLIENT_ID: str = os.getenv("REDDIT_CLIENT_ID", "")
    REDDIT_CLIENT_SECRET: str = os.getenv("REDDIT_CLIENT_SECRET", "")
    REDDIT_USER_AGENT: str = os.getenv("REDDIT_USER_AGENT", "OSINT_Reddit_Scraper_v1.0")
    REDDIT_USERNAME: str = os.getenv("REDDIT_USERNAME", "")
    REDDIT_PASSWORD: str = os.getenv("REDDIT_PASSWORD", "")

    # SQLite Database URL
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./reddit_osint.db")

    # API Secret Key
    SECRET_KEY: str = os.getenv("SECRET_KEY", "uaytech-osint-super-secret-key-2026")

    @property
    def is_reddit_configured(self) -> bool:
        return bool(self.REDDIT_CLIENT_ID and self.REDDIT_CLIENT_SECRET)

settings = Settings()
