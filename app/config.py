import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

# Manually load .env from the backend directory to be certain
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

class Settings(BaseSettings):
    # Database (Postgres)
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")
    
    # Supabase REST (Fallback)
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "")
    
    # API Keys
    RAPIDAPI_KEY: str = os.getenv("RAPIDAPI_KEY", "")
    ADMIN_API_KEY: str = os.getenv("ADMIN_API_KEY", "test-admin-key")
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["https://realjobs.dev", "https://www.realjobs.dev", "http://localhost:3000"]
    
    # Scheduler
    CRON_HOUR: str = "2,14"
    HEALTH_CHECK_INTERVAL: int = 30
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # Scraper
    SCRAPER_RATE_LIMIT_SECONDS: int = 5
    APIFY_API_TOKEN: str = ""

    model_config = SettingsConfigDict(extra="ignore")

settings = Settings()
with open(Path(__file__).parent.parent / "debug_url_check.txt", "w") as f:
    f.write(f"Loaded DATABASE_URL: {settings.DATABASE_URL}\n")
    f.write(f"ENV_PATH: {env_path}\n")
