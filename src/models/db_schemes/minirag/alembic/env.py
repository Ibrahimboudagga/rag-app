from logging.config import fileConfig
import sys
import os
from pathlib import Path

# Add src to python path to allow imports from schemes
current_file = Path(__file__).resolve()
project_root = current_file.parents[4]
sys.path.append(str(project_root))

from sqlalchemy import engine_from_config
from sqlalchemy import pool
from schemes import SQLAlchemy_Base

from alembic import context

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Manually load settings from .env to avoid pydantic-settings dependency
def load_env_settings():
    env_path = project_root / ".env"
    settings = {}
    if env_path.exists():
        with open(env_path, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    key, _, value = line.partition("=")
                    settings[key.strip()] = value.strip().strip("'").strip('"')
    return settings

settings = load_env_settings()

POSTGRES_USERNAME = settings.get("POSTGRES_USERNAME")
POSTGRES_PASSWORD = settings.get("POSTGRES_PASSWORD")
POSTGRES_HOST = settings.get("POSTGRES_HOST")
POSTGRES_PORT = settings.get("POSTGRES_PORT")
POSTGRES_MAIN_DATABASE = settings.get("POSTGRES_MAIN_DATABASE")

if POSTGRES_USERNAME and POSTGRES_MAIN_DATABASE:
    postgres_con = f"postgresql://{POSTGRES_USERNAME}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_MAIN_DATABASE}"
    config.set_main_option('sqlalchemy.url', postgres_con)
else:
    print("WARNING: Could not load usage database credentials from .env")


# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
target_metadata = SQLAlchemy_Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
