from pathlib import Path
import os

from alembic import context
from dotenv import load_dotenv
from sqlalchemy import create_engine, pool, text

import database.models
from database.models.base import Base


# --------------------------------------------------
# Database configuration
# --------------------------------------------------

DATABASE_DIR = Path(__file__).resolve().parents[1]
ENV_FILE = DATABASE_DIR / ".env"

load_dotenv(ENV_FILE)

DATABASE_URL = os.getenv("MIGRATION_DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError(
        "MIGRATION_DATABASE_URL is missing from database/.env"
    )


# --------------------------------------------------
# Alembic configuration
# --------------------------------------------------

config = context.config
target_metadata = Base.metadata


def include_name(name, type_, parent_names):
    """Restrict Alembic reflection to application tables in app schema."""

    if type_ == "schema":
        return name == "app"

    if type_ == "table":
        schema_name = parent_names.get("schema_name")
        return (
            schema_name == "app"
            and name != "alembic_version"
        )

    return True

def include_object(object, name, type_, reflected, compare_to):
    """Skip unreliable automatic comparison of one PostgreSQL expression index."""

    if (
        type_ == "index"
        and name == "uq_transit_zones_city_name_type"
    ):
        return False

    return True

# --------------------------------------------------
# Offline migrations
# --------------------------------------------------

def run_migrations_offline():
    context.configure(
        url=DATABASE_URL,
        include_object=include_object,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        include_schemas=True,
        include_name=include_name,
        version_table_schema="app",
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


# --------------------------------------------------
# Online migrations
# --------------------------------------------------

def run_migrations_online():

    engine = create_engine(
        DATABASE_URL,
        poolclass=pool.NullPool,
    )

    try:
        with engine.connect() as connection:
            connection.dialect.default_schema_name = "public"
            with connection.begin():

                # Prevent implicit schema resolution during reflection.
                connection.execute(
                    text("SET LOCAL search_path TO public")
                )

                context.configure(
                    connection=connection,
                    include_object=include_object,
                    target_metadata=target_metadata,
                    include_schemas=True,
                    include_name=include_name,
                    version_table_schema="app",
                    compare_type=True,
                )

                context.run_migrations()

    finally:
        engine.dispose()


# --------------------------------------------------
# Execute migrations
# --------------------------------------------------

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()