import os
from pathlib import Path

print(f"Current Working Directory: {os.getcwd()}")
print(f"Is there a .env here? {os.path.exists('.env')}")

# Look inside the app folder too
print(f"Is there a .env inside 'app' folder? {os.path.exists('app/.env')}")