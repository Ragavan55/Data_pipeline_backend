from pathlib import Path
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Ensure the database folder exists
db_dir = BASE_DIR / "data"
db_dir.mkdir(parents=True, exist_ok=True)

class Settings(BaseSettings):
    DATABASE_URL: str = f"sqlite:///{db_dir / 'app.db'}"
    UPLOAD_DIR: str = str(BASE_DIR / "uploads")
    # Add other settings as needed
    # Example: OPENAI_API_KEY: str = ""
    # Example: LANGUAGES: list[str] = ["en", "es", "fr"]

settings = Settings()

# Ensure the uploads folder exists
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)