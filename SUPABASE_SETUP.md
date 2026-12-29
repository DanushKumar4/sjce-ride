# Supabase PostgreSQL Setup Guide — SJCE Ride

This guide explains how to connect **SJCE Ride** to a Supabase PostgreSQL database for local development, data migration, and Vercel deployment while keeping the original SQLite mode intact as a fallback.

## 1. Create a Supabase Project

1. Sign in to [Supabase](https://supabase.com/) and create a new project.
2. Save the database password securely (never commit it to Git or place it in frontend files).
3. Go to **Connect** (or **Project Settings → Database**) and copy the **Transaction pooler** connection string (port `6543`) for serverless/Vercel and local use:

```text
postgresql://postgres.<PROJECT_REF>:<PASSWORD>@aws-0-<REGION>.pooler.supabase.com:6543/postgres?sslmode=require
```

> If your password contains special characters (`@`, `:`, `/`, `#`, `?`, `%`), URL-encode them first.

## 2. Apply the Schema

Option A — **Supabase SQL Editor**:
1. Open **SQL Editor** in your Supabase dashboard.
2. Paste and run the full contents of [`shared/schema.postgres.sql`](shared/schema.postgres.sql).

Option B — **Automatic on app startup / migration**:
- When `DATABASE_URL` is configured, `ride.init()` (called by `server.py`, `manage.py`, `wsgi.py`, and `api/index.py`) and `scripts/migrate_sqlite_to_postgres.py` execute `shared/schema.postgres.sql` inside an advisory-locked transaction using `CREATE TABLE IF NOT EXISTS` and `CREATE INDEX IF NOT EXISTS`.

All 12 existing tables and 6 indexes (including the 4 partial unique indexes) match [`shared/schema.sql`](shared/schema.sql). No extra tables or columns were invented.

## 3. Install Python Dependencies

```powershell
pip install -r requirements.txt
```

This installs `psycopg[binary]` (PostgreSQL driver with Python 3.11–3.14 compatibility) and `python-dotenv` (optional local `.env` loader).

## 4. Configure Environment Variables

Copy `.env.example` to `.env` for local development (`.env` is gitignored):

```powershell
Copy-Item .env.example .env
```

Set at minimum:

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | Supabase PostgreSQL connection string (`SUPABASE_DB_URL` is also accepted). Leave empty to keep local SQLite mode. |
| `RIDE_DEMO` | `1` for sample demo accounts, `0` for real accounts / production. |
| `RIDE_DB` | Local SQLite path used when `DATABASE_URL` is empty, and default source for migration. |
| `RIDE_DOMAIN` | College email domain (without `@`) for teacher/driver self-registration and `manage.py add-admin`. |
| `PORT` | Local server port (default `8765`). |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | Optional SMTP over TLS email delivery settings. |
| `RIDE_OFFICE_EMAIL`, `RIDE_OFFICE_PHONE` | Optional transport office email and phone link. |
| `RIDE_TILES` | Set `1` to enable online OpenStreetMap street tiles by default. |
| `BLOB_READ_WRITE_TOKEN` | Legacy Vercel Blob demo token (used only when `DATABASE_URL` is unset). |

Never put any database URL, password, or SMTP secret in HTML, CSS, or JavaScript files.

## 5. Run Locally Against Supabase

```powershell
py -3 server.py --open
```

- Student, teacher, and driver portal: `http://127.0.0.1:8765/`
- Admin portal: `http://127.0.0.1:8765/admin`

To provision real accounts on PostgreSQL (with `RIDE_DEMO=0` and `DATABASE_URL` set):

```powershell
py -3 manage.py add 24CS0001 student "Example Student" --route 04 --stop "Perumbakkam"
py -3 manage.py add FAC-100 teacher "Example Teacher" --route 04 --stop "Perumbakkam"
py -3 manage.py add 9000000099 driver "Example Driver" --buses 12,08
py -3 manage.py add-admin ADM-001 "Office Manager" office@yourcollege.edu "Super Administrator"
```

## 6. Migrate Existing SQLite Data (Safe & Non-Destructive)

Always dry-run first:

```powershell
python scripts/migrate_sqlite_to_postgres.py --sqlite data/ride.sqlite3 --dry-run
```

Then run the real migration (with `DATABASE_URL` set in `.env` or your shell):

```powershell
python scripts/migrate_sqlite_to_postgres.py --sqlite data/ride.sqlite3
```

What the script guarantees:
- Opens the source SQLite file read-only and never modifies or deletes it.
- Saves a timestamped online backup under `data/backups/` (or `--backup-dir`) before touching PostgreSQL.
- Runs schema creation, ordered table copy (respecting foreign keys), identity sequence resets, row-count verification, and foreign-key orphan checks inside **one PostgreSQL transaction**.
- Rolls back automatically on any mismatch or error.
- Never runs `DROP`, `TRUNCATE`, or `DELETE`.
- Keeps your original SQLite database intact as a rollback copy.

## 7. Deploy on Vercel (Manual — No Auto-Deploy)

1. In your Vercel project settings → **Environment Variables**, add:
   - `DATABASE_URL` (use the Supabase **Transaction pooler** URL on port `6543` with `?sslmode=require`)
   - `RIDE_DEMO` (`0` for production, `1` for demo)
   - Optional: `RIDE_DOMAIN`, `SMTP_*`, `RIDE_OFFICE_*`, `RIDE_TILES`
2. Vercel installs `requirements.txt` and bundles `shared/db.py` + `shared/schema.postgres.sql` via `vercel.json`.
3. When `DATABASE_URL` is set:
   - `/api/health` returns `{"service": "SJCE Ride", "storage": true, "database": "postgres", "roles": 4}`.
   - All portals share the persistent Supabase PostgreSQL database directly through `server.api(...)`.
   - When `DATABASE_URL` is unset, `api/index.py` retains the existing Vercel Blob snapshot fallback.
4. Keep demo mode disabled (`RIDE_DEMO=0`) before entering real student, teacher, or driver data.

## 8. Running Tests

Existing SQLite and API tests (no cloud credentials required):

```powershell
python -m unittest -v
```

Live PostgreSQL integration tests (use a **dedicated empty/disposable test database**, never production):

```powershell
$env:TEST_DATABASE_URL = "postgresql://..."
python -m unittest tests.test_postgres_integration -v
```

## 9. Rollback Instructions

To temporarily run on SQLite without changing code:
- Unset `DATABASE_URL` (and `SUPABASE_DB_URL`), or comment it out in `.env`.
- Run `py -3 server.py --open` — the app immediately uses `data/ride.sqlite3` (or `RIDE_DB`).

To restore the exact original repository state (on `main` branch, commit `ed73f5c`):

```powershell
git status
git checkout main
```

(Only run `git checkout main` after confirming you want to switch away from `supabase-integration`. Never delete `data/*.sqlite3` or `data/backups/` until Supabase is completely verified.)

## 10. Notes on Supabase RLS / Pooler

- SJCE Ride connects server-side from Python using `psycopg` v3 with `prepare_threshold=None` for Supavisor transaction pooling compatibility.
- Because no frontend code accesses Supabase directly via the browser JS client, keep database credentials strictly server-side.
- If you enable Row Level Security (RLS) on Supabase tables, note that the `postgres` role bypasses RLS; if you later switch to a restricted DB role, add policies matching server operations.
