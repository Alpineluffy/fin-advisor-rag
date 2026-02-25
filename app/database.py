# app/database.py
# ===============
# Sets up the connection between Python and PostgreSQL.
#
# KEY CONCEPTS:
# - "Engine": The connection pool — manages multiple connections to the database
# - "Session": A single conversation with the database (open → do stuff → close)
# - "Base": The parent class for all our database table definitions (models)

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import get_settings

settings = get_settings()

# Create the database engine
# -------------------------
# The engine doesn't connect immediately — it creates connections as needed.
# echo=True means it will print SQL statements to the console (helpful for learning!)
engine = create_engine(
    settings.database_url,
    echo=True,  # Set to False in production to reduce log noise
    pool_size=5,        # Keep 5 connections ready
    max_overflow=10,    # Allow up to 10 more under heavy load
)

# Session factory
# ---------------
# Each API request gets its own session. This ensures one request's
# database work doesn't interfere with another's.
SessionLocal = sessionmaker(
    autocommit=False,  # We control when changes are saved
    autoflush=False,   # We control when changes are sent to DB
    bind=engine,
)

# Base class for models
# --------------------
# All our table classes (in models.py) inherit from this.
Base = declarative_base()


def get_db():
    """
    Dependency that provides a database session to each API request.

    Usage in FastAPI:
        @app.get("/something")
        def my_endpoint(db: Session = Depends(get_db)):
            # use db here
            ...

    The 'yield' keyword means:
    1. Create a session and give it to the endpoint
    2. Wait for the endpoint to finish
    3. Close the session (in the 'finally' block)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
