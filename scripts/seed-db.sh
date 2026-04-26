#!/usr/bin/env bash
set -euo pipefail

if [ -z "${DATABASE_URL:-}" ]; then
  echo "DATABASE_URL is not set. Export DATABASE_URL before running seed-db.sh"
  exit 1
fi

if ! command -v psql >/dev/null 2>&1; then
  echo "psql is required for database seeding but was not found in PATH."
  exit 1
fi

SQL_CREATE_TABLES=$(cat <<'SQL'
CREATE TABLE IF NOT EXISTS app_users (
  id UUID PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  full_name TEXT NOT NULL,
  role TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS churn_accounts (
  customer_code TEXT PRIMARY KEY,
  monthly_charges NUMERIC(10, 2) NOT NULL,
  tenure_months INTEGER NOT NULL,
  contract_type TEXT NOT NULL,
  churn_probability NUMERIC(5, 4) NOT NULL,
  is_churned BOOLEAN NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
SQL
)

psql "${DATABASE_URL}" -v ON_ERROR_STOP=1 -c "${SQL_CREATE_TABLES}" >/dev/null

before_users=$(psql "${DATABASE_URL}" -Atc "SELECT COUNT(*) FROM app_users;")
before_accounts=$(psql "${DATABASE_URL}" -Atc "SELECT COUNT(*) FROM churn_accounts;")

SQL_SEED=$(cat <<'SQL'
INSERT INTO app_users (id, email, full_name, role)
VALUES ('00000000-0000-4000-8000-000000000001', 'admin@churnshield.dev', 'ChurnShield Admin', 'admin')
ON CONFLICT (email) DO NOTHING;

INSERT INTO churn_accounts (customer_code, monthly_charges, tenure_months, contract_type, churn_probability, is_churned)
VALUES
  ('CUST-0001', 95.00, 3, 'Month-to-month', 0.8120, TRUE),
  ('CUST-0002', 52.50, 36, 'One year', 0.2140, FALSE),
  ('CUST-0003', 120.99, 1, 'Month-to-month', 0.9010, TRUE),
  ('CUST-0004', 70.25, 18, 'Two year', 0.1760, FALSE),
  ('CUST-0005', 88.40, 9, 'Month-to-month', 0.6420, TRUE),
  ('CUST-0006', 45.10, 48, 'Two year', 0.0810, FALSE),
  ('CUST-0007', 77.77, 14, 'One year', 0.3550, FALSE),
  ('CUST-0008', 101.35, 5, 'Month-to-month', 0.7340, TRUE)
ON CONFLICT (customer_code) DO NOTHING;
SQL
)

psql "${DATABASE_URL}" -v ON_ERROR_STOP=1 -c "${SQL_SEED}" >/dev/null

after_users=$(psql "${DATABASE_URL}" -Atc "SELECT COUNT(*) FROM app_users;")
after_accounts=$(psql "${DATABASE_URL}" -Atc "SELECT COUNT(*) FROM churn_accounts;")

created_users=$((after_users - before_users))
created_accounts=$((after_accounts - before_accounts))

if [ "${created_users}" -lt 0 ]; then
  created_users=0
fi

if [ "${created_accounts}" -lt 0 ]; then
  created_accounts=0
fi

skipped_users=$((1 - created_users))
if [ "${skipped_users}" -lt 0 ]; then
  skipped_users=0
fi

sample_total=8
skipped_accounts=$((sample_total - created_accounts))
if [ "${skipped_accounts}" -lt 0 ]; then
  skipped_accounts=0
fi

echo "Seed summary:"
echo "- admin users created: ${created_users}, skipped: ${skipped_users}"
echo "- sample churn records created: ${created_accounts}, skipped: ${skipped_accounts}"
echo "Seeding complete (idempotent)."
