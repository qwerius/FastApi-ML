# app/database/db.py
from sqlalchemy import create_engine, text
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


# =========================
# KONFIG DATABASE
# =========================
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "password")
DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "ml_api")

DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DATABASE_URL, echo=True, future=True)

# =========================
# CEK API KEY DENGAN EXPIRE
# =========================
def is_valid_api_key(api_key: str) -> bool:
    """
    Mengecek apakah API Key valid dan belum kadaluarsa.
    Tabel api_keys minimal punya kolom:
        - api_key (TEXT)
        - expired_at (TIMESTAMP) opsional
    """
    query = text("""
        SELECT COUNT(*) 
        FROM api_keys 
        WHERE api_key = :key 
          AND (expired_at IS NULL OR expired_at > NOW())
    """)
    with engine.connect() as conn:
        result = conn.execute(query, {"key": api_key}).scalar()
        return result > 0
