from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./flight_tracker.db"
    CHECK_INTERVAL_MINUTES: int = 60

    class Config:
        env_file = ".env"

settings = Settings()
