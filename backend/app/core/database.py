import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base

# PostgreSQL database connection
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://sardor:@localhost:5433/human_monitor_db"
)

engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True
)

Base = declarative_base()