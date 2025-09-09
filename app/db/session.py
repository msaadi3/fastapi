# app/db/session.py
# from typing import AsyncGenerator
# from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
# from app.core.config import settings

# # 1) Create the async engine
# engine = create_async_engine(
#     settings.database_url,
#     echo=False,           # set True while debugging; logs SQL
#     future=True,
#     pool_pre_ping=True,   # checks connections are alive (helps long-lived pool)
# )

# # 2) Create an async session factory
# AsyncSessionLocal = async_sessionmaker(
#     engine,
#     class_=AsyncSession,
#     expire_on_commit=False,  # prevents attributes from being expired after commit
# )

# # 3) Dependency for endpoints: yields an AsyncSession
# async def get_db() -> AsyncGenerator[AsyncSession, None]:
#     """
#     Async dependency to provide a database session to path operations.

#     Usage:
#         async def endpoint(db: AsyncSession = Depends(get_db)):
#             await db.execute(...)
#     """
#     async with AsyncSessionLocal() as session:
#         yield session


from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from app.core.config import settings
from typing import AsyncGenerator

# Base class for models
Base = declarative_base()

# Async engine (Neon URL already has ?sslmode=require in .env)
engine = create_async_engine(
    settings.database_url,
    echo=True,      # log SQL queries in dev
    pool_pre_ping=True,       # validate connections
)

# Factory for DB sessions
async_session_maker = async_sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
    class_=AsyncSession,
)

# Dependency for routes
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session
