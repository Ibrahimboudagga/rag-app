import sys
import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError

# Emulate env.py path logic
current_file = Path(__file__).resolve()
# src/models/db_schemes/minirag/debug_connection.py -> src is 3 levels up
# NO, env.py was in alembic/env.py (4 levels).
# This file is in minirag/ (3 levels).
project_root = current_file.parents[3]

def load_env_settings():
    env_path = project_root / ".env"
    settings = {}
    print(f"Loading .env from: {env_path}")
    if env_path.exists():
        with open(env_path, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    key, _, value = line.partition("=")
                    settings[key.strip()] = value.strip()
    else:
        print("ERROR: .env file not found!")
    return settings

settings = load_env_settings()

POSTGRES_USERNAME = settings.get("POSTGRES_USERNAME")
POSTGRES_PASSWORD = settings.get("POSTGRES_PASSWORD")
POSTGRES_HOST = settings.get("POSTGRES_HOST")
POSTGRES_PORT = settings.get("POSTGRES_PORT")
POSTGRES_MAIN_DATABASE = settings.get("POSTGRES_MAIN_DATABASE")

print(f"User: {POSTGRES_USERNAME}")
print(f"Host: {POSTGRES_HOST}")
print(f"Port: {POSTGRES_PORT}")
print(f"DB: {POSTGRES_MAIN_DATABASE}")

if POSTGRES_USERNAME and POSTGRES_MAIN_DATABASE:
    url = f'postgresql://{POSTGRES_USERNAME}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_MAIN_DATABASE}'
    print("Attempting to connect...")
    try:
        engine = create_engine(url)
        with engine.connect() as conn:
            print("Successfully connected to the database!")
            result = conn.execute("SELECT 1").fetchone()
            print(f"Test query result: {result}")
    except OperationalError as e:
        print(f"Connection failed: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
else:
    print("Missing database configuration in .env")
