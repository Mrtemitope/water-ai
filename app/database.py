# app/database.py

import os
import sys
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# 1. Safely find and load the .env file from the root directory
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

# 2. Retrieve the Database URL
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

# 3. Safety Check: Stop the app immediately if the URL is missing
if not SQLALCHEMY_DATABASE_URL:
    print("❌ FATAL ERROR: DATABASE_URL not found in your .env file!")
    print("Please ensure your Neon.tech URL is saved in the .env file.")
    sys.exit(1)

# 4. Create the SQLAlchemy Engine (The bridge to Neon PostgreSQL)
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# 5. Create the Session Class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 6. Initialization Function (Creates tables in Neon)
def init_db():
    from app.models import Base
    Base.metadata.create_all(bind=engine)

# 7. Dependency Function (Used in FastAPI to securely talk to the DB)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()