import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./fastapi.db")
    API_V1_STR: str = "/api"
    PROJECT_NAME: str = "FastUMI API"

settings = Settings()
