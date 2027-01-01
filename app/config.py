import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Settings:
    app_name = "خدمات مطروح"
    database_url = os.getenv("DATABASE_URL", "sqlite:///./matrouh_demo.db")
    secret_key = os.getenv("SECRET_KEY", "")
    token_expire_minutes = int(os.getenv("TOKEN_EXPIRE_MINUTES", "60"))
    admin_username = os.getenv("ADMIN_USERNAME", "")
    admin_password = os.getenv("ADMIN_PASSWORD", "")
    ai_api_key = os.getenv("AI_API_KEY", "")
    ai_api_url = os.getenv("AI_API_URL", "https://api.openai.com/v1/chat/completions")
    ai_model = os.getenv("AI_MODEL", "gpt-4o-mini")
    ai_embedding_api_url = os.getenv("AI_EMBEDDING_API_URL", "https://api.openai.com/v1/embeddings")
    ai_embedding_model = os.getenv("AI_EMBEDDING_MODEL", "text-embedding-3-small")
    ai_timeout_seconds = float(os.getenv("AI_TIMEOUT_SECONDS", "15"))
    upload_dir = Path(os.getenv("UPLOAD_DIR", str(BASE_DIR / "uploads")))
    max_upload_bytes = 5 * 1024 * 1024


settings = Settings()
