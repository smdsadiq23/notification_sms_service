from pydantic_settings import BaseSettings
from dotenv import load_dotenv
from pathlib import Path

# Forcefully load .env before Pydantic reads environment variables
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

class Settings(BaseSettings):
    DATABASE_URL: str

    class Config:
        env_file = env_path
        env_file_encoding = 'utf-8'
        extra = "allow"

settings = Settings()

print("Loaded DATABASE_URL:", settings.DATABASE_URL)  # Debug output