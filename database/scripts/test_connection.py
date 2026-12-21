import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError


# 1. Locate the database directory
DATABASE_DIR = Path(__file__).resolve().parents[1]

# 2. Load environment variables
ENV_FILE = DATABASE_DIR / ".env"
load_dotenv(ENV_FILE)

# 3. Get the migration database URL
DATABASE_URL = os.getenv("MIGRATION_DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError(
        "MIGRATION_DATABASE_URL is missing from database/.env"
    )


# 4. Create the SQLAlchemy engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)


def test_migration_connection():
    """Verify PostgreSQL migration account connectivity."""

    try:
        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        current_database() AS database_name,
                        current_user AS database_user,
                        current_schema() AS active_schema,
                        version() AS server_version
                """)
            )

            details = result.mappings().one()

            print("\nMIGRATION CONNECTION SUCCESSFUL")
            print("--------------------------------")
            print("Database:", details["database_name"])
            print("User:", details["database_user"])
            print("Schema:", details["active_schema"])
            print("PostgreSQL:", details["server_version"])

            # Verify expected database
            assert details["database_name"] == "voyage_connect"

            # Verify migration account
            assert details["database_user"] == "voyage_owner"

            # Verify active schema
            assert details["active_schema"] == "app"

            print("\nAll migration connection checks passed!")

    except SQLAlchemyError as error:
        print("\nDATABASE CONNECTION FAILED")
        print("Error type:", type(error).__name__)
        print("Error:", error)
        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    test_migration_connection()