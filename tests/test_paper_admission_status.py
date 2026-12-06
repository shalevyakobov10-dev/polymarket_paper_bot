from __future__ import annotations

import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

from paper_admission_status import read_paper_admission_status


class PaperAdmissionStatusTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.database = self.root / "admission.sqlite3"
        self.lock = self.root / "admission.lock"
        connection = sqlite3.connect(self.database)
        connection.execute("""
            CREATE TABLE portfolio_admissions (
                admission_id TEXT PRIMARY KEY,
                venue TEXT NOT NULL,
                exposure_usd TEXT NOT NULL,
                positions INTEGER NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                reconciled_at TEXT,
                ledger_entry_id TEXT
            )
        """)
        connection.commit()
        connection.close()
        self.lock.write_text("", encoding="utf-8")
        self.lock.chmod(0o600)

    def insert(self, status: str, admission_id: str) -> None:
        connection = sqlite3.connect(self.database)
        try:
            connection.execute(
                "INSERT INTO portfolio_admissions "
                "(admission_id,venue,exposure_usd,positions,status,created_at,updated_at) "
                "VALUES(?,?,?,?,?,?,?)",
                (admission_id, "POLYMARKET", "10", 1, status,
                 "2026-12-05T00:00:00+00:00", "2026-12-05T00:00:00+00:00"),
            )
            connection.commit()
        finally:
            connection.close()

    def test_reports_counts_without_authorizing_or_integrating_execution(self):
        self.insert("PENDING", "pending-1")
        self.insert("AWAITING_RECONCILIATION", "awaiting-1")
        self.insert("RECONCILED", "reconciled-1")
        self.insert("RELEASED", "released-1")

        result = read_paper_admission_status(self.database, self.lock)

        self.assertTrue(result["available"])
        self.assertEqual(result["pending_count"], 1)
        self.assertEqual(result["awaiting_reconciliation_count"], 1)
        self.assertEqual(result["unresolved_count"], 2)
        self.assertEqual(result["reconciled_count"], 1)
        self.assertEqual(result["released_count"], 1)
        self.assertEqual(result["status"], "degraded")
        self.assertFalse(result["runtime_integrated_into_event_engine"])
        self.assertFalse(result["runtime_integrated_into_perps_engine"])
        self.assertFalse(result["order_admission_allowed"])
        self.assertFalse(result["live_execution_enabled"])
        self.assertEqual(result["execution"], "none")

    def test_coordinator_health_is_separate_from_engine_integration_status(self):
        result = read_paper_admission_status(self.database, self.lock)
        self.assertEqual(result["status"], "degraded")
        self.assertEqual(result["coordinator_status"], "healthy")
        self.assertEqual(result["integration_status"], "not_integrated")
        self.assertEqual(result["reason_code"], "runtime_not_integrated_into_engines")
        self.assertTrue(result["admission_lock_file_safe"])
        self.assertEqual(result["unresolved_count"], 0)

    def test_missing_lock_degrades_without_creating_it(self):
        self.lock.unlink()
        result = read_paper_admission_status(self.database, self.lock)
        self.assertEqual(result["status"], "degraded")
        self.assertFalse(result["admission_lock_file_present"])
        self.assertFalse(self.lock.exists())
        self.assertFalse(result["order_admission_allowed"])

    def test_missing_database_is_unavailable_and_is_not_created(self):
        self.database.unlink()
        result = read_paper_admission_status(self.database, self.lock)
        self.assertEqual(result["status"], "unavailable")
        self.assertFalse(result["available"])
        self.assertFalse(self.database.exists())

    def test_symlinked_database_is_rejected(self):
        target = self.root / "real.sqlite3"
        target.write_bytes(self.database.read_bytes())
        self.database.unlink()
        self.database.symlink_to(target)
        result = read_paper_admission_status(self.database, self.lock)
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["reason_code"], "coordinator_database_missing_or_unsafe")

    def test_incomplete_schema_is_unavailable(self):
        connection = sqlite3.connect(self.database)
        connection.execute("DROP TABLE portfolio_admissions")
        connection.execute("CREATE TABLE portfolio_admissions (status TEXT)")
        connection.commit()
        connection.close()
        result = read_paper_admission_status(self.database, self.lock)
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["reason_code"], "coordinator_schema_incomplete")

    def test_symlinked_lock_is_not_trusted(self):
        self.lock.unlink()
        target = self.root / "other.lock"
        target.write_text("", encoding="utf-8")
        target.chmod(0o600)
        self.lock.symlink_to(target)
        result = read_paper_admission_status(self.database, self.lock)
        self.assertEqual(result["status"], "degraded")
        self.assertTrue(result["admission_lock_file_present"])
        self.assertFalse(result["admission_lock_file_safe"])

    def test_unexpected_reservation_status_is_unavailable(self):
        connection = sqlite3.connect(self.database)
        connection.execute(
            "INSERT INTO portfolio_admissions "
            "(admission_id,venue,exposure_usd,positions,status,created_at,updated_at) "
            "VALUES('bad','POLYMARKET','10',1,'UNKNOWN','now','now')"
        )
        connection.commit()
        connection.close()
        result = read_paper_admission_status(self.database, self.lock)
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["reason_code"], "coordinator_status_values_invalid")


if __name__ == "__main__":
    unittest.main()
