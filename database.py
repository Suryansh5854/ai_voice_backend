# database.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base

# ⚠️ REPLACE 'user:password' with your real Postgres credentials!
# Format: postgresql+asyncpg://user:password@localhost/dbname
DATABASE_URL = "postgresql+asyncpg://postgres:#Tejas0903@localhost/ai_voice_db"

engine = create_async_engine(DATABASE_URL, echo=True)

# This is the factory that gives us database sessions
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

Base = declarative_base()

# Dependency to get the DB session in FastAPI
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session