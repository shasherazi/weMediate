import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    MONGODB_URI = os.getenv("MONGODB_URI")
    DATABASE_NAME = "mediation"
    CORS_ORIGINS = ["http://localhost:5173"]


settings = Settings()
