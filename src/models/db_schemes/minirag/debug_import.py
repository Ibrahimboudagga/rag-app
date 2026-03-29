import sys
from pathlib import Path

# Simulate path addition as in env.py
current_file = Path(__file__).resolve()
# debug_import.py will be in src/models/db_schemes/minirag/
# so we need to go up 3 levels to reach src?
# env.py was in alembic/env.py (4 levels from src)
# This file is in minirag/ (3 levels from src)
# src/models/db_schemes/minirag/debug_import.py
project_root = current_file.parents[3]
sys.path.append(str(project_root))

print(f"Added to path: {project_root}")

try:
    from helpers.config import get_settings
    print("Successfully imported helpers.config")
    settings = get_settings()
    print(f"Settings loaded. DB: {settings.POSTGRES_MAIN_DATABASE}")
except ImportError as e:
    print(f"ImportError: {e}")
except Exception as e:
    print(f"Error: {e}")
