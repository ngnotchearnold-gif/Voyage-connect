Voyage Connect — Database Engineering Handover

Status: Schema provisioned and initial automated QA passed
Database: PostgreSQL 19
ORM: SQLAlchemy 2.0
Migrations: Alembic
Schema: "app"
Current migration: "50d4bbffc48a"

1. Database scope

The database contains 29 application tables across these domains:

- Identity and access management
- Geography and currencies
- eSIM catalogue and pricing
- Orders, payments and refunds
- Provisioning and eSIM profiles
- Traveller management
- Emergency and embassy information
- Cities and transit information
- Audit logging

The Alembic version table is internal and is not included in the 29 application tables.

2. Database architecture and security

- UUID primary keys are used.
- Monetary values use PostgreSQL "NUMERIC", not floating-point types.
- Time-sensitive records use timezone-aware timestamps.
- Foreign keys and CHECK constraints enforce database-level integrity.
- Historical and financial records are protected against inappropriate cascading deletion.
- The "app" schema separates application objects from PostgreSQL's public schema.
- "voyage_owner" is used for database migrations.
- "voyage_app" is the restricted runtime role.
- The runtime role has no schema CREATE privilege.
- The runtime role cannot UPDATE or DELETE audit log records.

Credentials: Database credentials are stored locally in "database/.env". Never commit this file or share its contents.

3. Migration status

All implemented migrations have been applied.

Current revision:

"50d4bbffc48a"

Alembic's autogenerate check previously reported:

"No new upgrade operations detected."

The transit-zone expression index is deliberately excluded from automatic comparison because of an Alembic expression-index reflection mismatch. Its presence is verified separately by an automated test.

4. Automated QA results

Command:

"python -m pytest database/tests/test_database.py -v"

Latest result:

7 passed in 7.92 seconds.

Verified:

1. All 29 application tables exist.
2. Foreign-key and CHECK constraints are validated.
3. Runtime role permissions are restricted as intended.
4. Invalid city-country foreign keys are rejected.
5. The transit-zone expression index exists.
6. The plan-price exclusion constraint exists.
7. The expected Alembic revision is installed.

These tests verify schema and selected database protections. They do not replace backend integration testing.

5. Backend responsibilities

The backend team must implement and test the following business rules:

Payments and refunds

- Enforce that cumulative refunds never exceed the captured payment amount.
- Process payment webhooks idempotently.
- Verify webhook signatures before trusting event payloads.
- Handle duplicate and out-of-order webhook events safely.

Provisioning and eSIM profiles

- Create a new provisioning-attempt record for every attempt.
- Do not overwrite previous attempts.
- Reconcile timeouts with the provider before retrying.
- Validate eSIM assignment against the purchased order quantity.
- Ensure the assigned traveller belongs to the order owner.
- Store provider credentials securely.

Idempotency

- Atomically claim idempotency keys.
- Reject reuse of a key with a different request hash.
- Store and return the original response for valid retries.
- Handle concurrent requests safely.

Status lifecycles

- Enforce legal status transitions in transactional backend logic.
- Do not treat database CHECK constraints as transition enforcement.
- Restrict publication of emergency, embassy and transit records to appropriately verified information.

Audit logging

- Write audit records for important operations.
- Do not expose update or delete operations for audit logs through ordinary application functionality.

6. Important engineering notes

Some cross-table and multi-row rules cannot be enforced by ordinary row-level CHECK constraints. The backend must enforce them transactionally, or the team must agree on appropriate database triggers.

The plan-price exclusion constraint exists in PostgreSQL and has a test verifying its presence. Its representation in SQLAlchemy metadata should be reviewed separately to keep migration metadata aligned with the live database.

7. How to verify the database

From the repository root, with the database virtual environment activated:

python -m pytest database/tests/test_database.py -v
alembic current
alembic check

Expected migration revision:

"50d4bbffc48a"

8. Ownership and handover

Database & Data Architect

- Owns schema design and database migrations.
- Reviews changes to tables, relationships, constraints and indexes.
- Maintains database documentation and integrity tests.
- Coordinates database changes with backend developers.

Backend team

- Owns API implementation and business logic.
- Implements transactional workflows and lifecycle transitions.
- Adds integration tests for real application use cases.
- Coordinates schema changes before depending on new database structures.

Handover principle: Backend development should use the approved schema and must not independently modify production database structures outside the agreed migration process.
