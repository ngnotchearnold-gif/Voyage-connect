import os
import uuid
from pathlib import Path

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import IntegrityError


DATABASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(DATABASE_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing from database/.env")


EXPECTED_TABLES = {
    "users",
    "roles",
    "user_roles",
    "email_verifications",
    "user_sessions",
    "countries",
    "currencies",
    "esim_providers",
    "plans",
    "provider_plans",
    "plan_coverage",
    "plan_prices",
    "orders",
    "order_items",
    "payments",
    "payment_webhook_events",
    "refunds",
    "provisioning_attempts",
    "esim_profiles",
    "idempotency_keys",
    "travellers",
    "data_sources",
    "emergency_contacts",
    "embassy_missions",
    "embassy_contacts",
    "cities",
    "transit_zones",
    "transit_fare_rules",
    "audit_logs",
}


@pytest.fixture(scope="module")
def engine():
    db_engine = create_engine(DATABASE_URL)
    yield db_engine
    db_engine.dispose()


def test_all_29_application_tables_exist(engine):
    inspector = inspect(engine)

    actual_tables = set(inspector.get_table_names(schema="app"))
    actual_tables.discard("alembic_version")

    assert actual_tables == EXPECTED_TABLES
    assert len(actual_tables) == 29


def test_all_foreign_keys_and_checks_are_validated(engine):
    with engine.connect() as connection:
        unvalidated = connection.execute(
            text("""
                SELECT conname, contype
                FROM pg_constraint
                WHERE connamespace = 'app'::regnamespace
                  AND contype IN ('f', 'c')
                  AND NOT convalidated
            """)
        ).fetchall()

    assert unvalidated == []


def test_application_role_has_restricted_permissions(engine):
    with engine.connect() as connection:
        permissions = connection.execute(
            text("""
                SELECT
                    current_user,
                    has_schema_privilege(current_user, 'app', 'USAGE'),
                    has_schema_privilege(current_user, 'app', 'CREATE'),
                    has_table_privilege(current_user, 'app.audit_logs', 'SELECT'),
                    has_table_privilege(current_user, 'app.audit_logs', 'INSERT'),
                    has_table_privilege(current_user, 'app.audit_logs', 'UPDATE'),
                    has_table_privilege(current_user, 'app.audit_logs', 'DELETE')
            """)
        ).one()

    (
        database_user,
        schema_usage,
        schema_create,
        audit_select,
        audit_insert,
        audit_update,
        audit_delete,
    ) = permissions

    assert database_user == "voyage_app"
    assert schema_usage is True
    assert schema_create is False
    assert audit_select is True
    assert audit_insert is True
    assert audit_update is False
    assert audit_delete is False


def test_database_rejects_invalid_city_country_foreign_key(engine):
    with engine.connect() as connection:
        invalid_code = connection.execute(
            text("""
                SELECT candidate
                FROM unnest(ARRAY['ZZ', 'QZ', 'XX', 'QQ']::char(2)[])
                     AS candidates(candidate)
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM app.countries
                    WHERE code = candidate
                )
                LIMIT 1
            """)
        ).scalar_one_or_none()

    if invalid_code is None:
        pytest.skip("No unused test country code was available.")

    with pytest.raises(IntegrityError):
        with engine.begin() as connection:
            connection.execute(
                text("""
                    INSERT INTO app.cities
                        (id, country_code, name, timezone)
                    VALUES
                        (:id, :country_code, :name, :timezone)
                """),
                {
                    "id": uuid.uuid4(),
                    "country_code": invalid_code,
                    "name": "Automated FK Test",
                    "timezone": "UTC",
                },
            )


def test_transit_zone_expression_index_exists(engine):
    with engine.connect() as connection:
        exists = connection.execute(
            text("""
                SELECT EXISTS (
                    SELECT 1
                    FROM pg_indexes
                    WHERE schemaname = 'app'
                      AND indexname = 'uq_transit_zones_city_name_type'
                )
            """)
        ).scalar_one()

    assert exists is True


def test_plan_price_exclusion_constraint_exists(engine):
    with engine.connect() as connection:
        count = connection.execute(
            text("""
                SELECT COUNT(*)
                FROM pg_constraint
                WHERE connamespace = 'app'::regnamespace
                  AND contype = 'x'
            """)
        ).scalar_one()

    assert count >= 1


def test_expected_alembic_revision_is_installed(engine):
    with engine.connect() as connection:
        revision = connection.execute(
            text("SELECT version_num FROM app.alembic_version")
        ).scalar_one()

    assert revision == "50d4bbffc48a"