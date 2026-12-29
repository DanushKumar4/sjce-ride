"""Adapter, schema, migration backup, and optional live PostgreSQL tests.

Live PostgreSQL tests run only when TEST_DATABASE_URL is explicitly set to a
dedicated disposable test database (so they never touch a production DB).
"""

import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from api import index
from scripts import migrate_sqlite_to_postgres as migrator
from shared import db
from student_teacher_driver import ride


class AdapterUnitTests(unittest.TestCase):
    def test_translate_placeholders_preserves_quoted_strings(self):
        sql = "SELECT * FROM users WHERE name='who?''s?' AND id=? AND role=?"
        self.assertEqual(
            db.translate_placeholders(sql),
            "SELECT * FROM users WHERE name='who?''s?' AND id=%s AND role=%s",
        )

    def test_split_statements_ignores_comments_and_quoted_semicolons(self):
        script = (
            "-- comment; with semicolon\n"
            "CREATE TABLE t (a TEXT DEFAULT 'x;y');\n"
            "CREATE INDEX idx ON t (a);"
        )
        stmts = db.split_statements(script)
        self.assertEqual(len(stmts), 2)
        self.assertTrue(stmts[0].startswith("CREATE TABLE t"))
        self.assertTrue(stmts[1].startswith("CREATE INDEX idx"))

    def test_pg_row_matches_sqlite_row_semantics(self):
        row = db.PgRow(("id", "role", "name"), (7, "student", "Karthik S."))
        self.assertEqual(row["id"], 7)
        self.assertEqual(row[1], "student")
        self.assertEqual(len(row), 3)
        self.assertEqual(tuple(row), (7, "student", "Karthik S."))
        self.assertEqual(dict(row), {"id": 7, "role": "student", "name": "Karthik S."})

    def test_postgres_schema_covers_all_sqlite_tables_and_indexes(self):
        sqlite_schema = (ride.ROOT / "shared/schema.sql").read_text(encoding="utf-8")
        pg_schema = (ride.ROOT / "shared/schema.postgres.sql").read_text(encoding="utf-8")
        expected_tables = [t for t, _ in migrator.TABLES]
        for table in expected_tables:
            self.assertIn(f"CREATE TABLE IF NOT EXISTS {table}", sqlite_schema)
            self.assertIn(f"CREATE TABLE IF NOT EXISTS {table}", pg_schema)
        for idx in (
            "driver_busy",
            "bus_busy",
            "inbox",
            "reserved_bus",
            "reserved_driver",
            "case_activity",
        ):
            self.assertIn(f"INDEX IF NOT EXISTS {idx}", sqlite_schema)
            self.assertIn(f"INDEX IF NOT EXISTS {idx}", pg_schema)
        self.assertIn("stamp DOUBLE PRECISION", pg_schema)
        self.assertNotIn("PRAGMA", pg_schema)

    def test_health_endpoint_reports_postgres_when_configured(self):
        captured = []
        with patch.dict(os.environ, {"DATABASE_URL": "postgresql://example/db"}, clear=False):
            body = index.app(
                {"PATH_INFO": "/api/health", "QUERY_STRING": "op=health", "REQUEST_METHOD": "GET"},
                lambda status, headers: captured.append(status),
            )
        self.assertTrue(captured[0].startswith("200"))
        payload = b"".join(body).decode()
        self.assertIn('"database": "postgres"', payload)
        self.assertIn('"storage": true', payload)

    def test_migration_backup_and_dry_run_do_not_modify_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "source.sqlite3"
            old_db, old_demo = ride.DB, ride.DEMO
            try:
                ride.DB = src
                ride.DEMO = True
                ride.init()
                with ride.database() as c:
                    c.execute(
                        "INSERT INTO sessions VALUES(?,?,?)",
                        (ride.digest("tok"), "22CS1048", ride.now() + 3600),
                    )
                original_bytes = src.read_bytes()
                result = migrator.migrate(src, dry_run=True, backup_dir=tmp_path / "backups")
                self.assertFalse(result["migrated"])
                self.assertTrue(Path(result["backup"]).is_file())
                self.assertEqual(src.read_bytes(), original_bytes)
                self.assertEqual(result["source_counts"]["users"], 6)
                self.assertEqual(result["source_counts"]["sessions"], 1)
                # Ensure backup itself is a valid SQLite copy with matching data.
                bconn = sqlite3.connect(result["backup"])
                try:
                    self.assertEqual(
                        bconn.execute("SELECT COUNT(*) FROM users").fetchone()[0], 6
                    )
                finally:
                    bconn.close()
            finally:
                ride.DB, ride.DEMO = old_db, old_demo


@unittest.skipUnless(
    os.environ.get("TEST_DATABASE_URL"),
    "Set TEST_DATABASE_URL to a disposable PostgreSQL database to run live tests.",
)
class LivePostgresTests(unittest.TestCase):
    def setUp(self):
        self.env_patch = patch.dict(
            os.environ, {"DATABASE_URL": os.environ["TEST_DATABASE_URL"]}, clear=False
        )
        self.env_patch.start()
        self.addCleanup(self.env_patch.stop)
        ride.init()

    def test_live_schema_and_auth_roundtrip(self):
        import server

        res = server.auth(
            "login", {"role": "student", "id": "22CS1048", "password": "RideDemo!26"}
        )
        token = res["token"]
        with ride.database() as c:
            state = ride.operate(c, token, "state", {"direction": "college"})
            self.assertEqual(state["user"]["role"], "student")
            ride.operate(c, token, "logout", {"direction": "college"})


if __name__ == "__main__":
    unittest.main()
