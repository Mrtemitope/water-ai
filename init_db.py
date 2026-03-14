# init_db.py
import sys
from app.database import init_db

if __name__ == "__main__":
    print("Connecting to Water Ai Database...")
    try:
        init_db()
        print("✅ Success! Your Elite Tables are now live in the cloud.")
    except Exception as e:
        print(f"❌ Error during initialization: {e}")
        sys.exit(1)