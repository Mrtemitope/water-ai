# test_limit.py
from app.database import SessionLocal
from app.memory import get_session_history  # <--- WE CHANGED THIS LINE

# Create a manual database connection
db = SessionLocal()

try:
    # Use your actual session UUID here
    session_id = "test-session-1" 
    
    # We call the function directly now
    history = get_session_history(db, session_id)
    
    print("\n--- DATABASE CHECK ---")
    print(f"Session: {session_id}")
    print(f"Messages Found: {len(history)}")
    print("----------------------\n")

finally:
    db.close()