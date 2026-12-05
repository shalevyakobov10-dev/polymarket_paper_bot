"""Read-only, sanitized status for the shared Paper admission coordinator.

This module never initializes or creates the coordinator database, acquires the
admission lock, reconciles reservations, or authorizes an order.
"""
from __future__ import annotations

import os
import sqlite3
import stat
from pathlib import Path
from urllib.parse import quote
from typing import Any


_REQUIRED_COLUMNS = {
    "admission_id", "venue", "exposure_usd", "positions", "status",
    "created_at", "updated_at", "reconciled_at", "ledger_entry_id",
}
_NONTERMINAL = {"PENDING", "AWAITING_RECONCILIATION"}
_ALLOWED = _NONTERMINAL | {"RECONCILED", "RELEASED"}


def _unavailable(reason: str) -> dict[str, Any]:
    return {
        "mode": "PAPER_ADMISSION_STATUS",
        "status": "unavailable",
        "coordinator_status": "unavailable",
        "integration_status": "not_integrated",
        "available": False,
        "reason_code": reason,
        "coordinator_database_verified": False,
        "coordinator_schema_verified": False,
        "admission_lock_file_present": False,
        "admission_lock_file_safe": False,
        "admission_lock_parent_safe": False,
        "pending_count": None,
        "awaiting_reconciliation_count": None,
        "unresolved_count": None,
        "reconciled_count": None,
        "released_count": None,
        "runtime_integrated_into_event_engine": False,
        "runtime_integrated_into_perps_engine": False,
        "order_admission_allowed": False,
        "live_execution_enabled": False,
        "execution": "none",
    }


def read_paper_admission_status(
    coordinator_database_path: str | Path,
    admission_lock_path: str | Path,
) -> dict[str, Any]:
    """Read coordinator counts without creating files or mutating SQLite state."""
    database = Path(coordinator_database_path).expanduser().absolute()
    lock = Path(admission_lock_path).expanduser().absolute()

    if database.is_symlink() or not database.is_file():
        return _unavailable("coordinator_database_missing_or_unsafe")
    try:
        resolved = database.resolve(strict=True)
        uri = f"file:{quote(str(resolved), safe='/')}?mode=ro"
        connection = sqlite3.connect(uri, uri=True, timeout=2.0)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA query_only=ON")
        connection.execute("PRAGMA busy_timeout=2000")
    except (OSError, sqlite3.Error, ValueError):
        return _unavailable("coordinator_database_unreadable")

    try:
        columns = {
            str(row["name"])
            for row in connection.execute(
                "PRAGMA table_info(portfolio_admissions)"
            ).fetchall()
        }
        if not _REQUIRED_COLUMNS.issubset(columns):
            return _unavailable("coordinator_schema_incomplete")
        rows = connection.execute(
            "SELECT status,COUNT(*) AS count FROM portfolio_admissions GROUP BY status"
        ).fetchall()
        counts = {str(row["status"]): int(row["count"]) for row in rows}
        if set(counts) - _ALLOWED or any(value < 0 for value in counts.values()):
            return _unavailable("coordinator_status_values_invalid")
    except sqlite3.Error:
        return _unavailable("coordinator_database_query_failed")
    finally:
        connection.close()

    lock_present = lock.exists() or lock.is_symlink()
    lock_safe = False
    lock_parent_safe = False
    try:
        parent = lock.parent
        parent_metadata = parent.stat(follow_symlinks=False)
        lock_parent_safe = (
            not parent.is_symlink()
            and parent.resolve(strict=True) == parent
            and stat.S_ISDIR(parent_metadata.st_mode)
            and parent_metadata.st_uid == os.geteuid()
            and stat.S_IMODE(parent_metadata.st_mode) & 0o022 == 0
        )
    except (OSError, AttributeError):
        lock_parent_safe = False
    if lock_present and not lock.is_symlink() and lock_parent_safe:
        try:
            metadata = lock.stat(follow_symlinks=False)
            lock_safe = (
                stat.S_ISREG(metadata.st_mode)
                and metadata.st_nlink == 1
                and metadata.st_uid == os.geteuid()
                and stat.S_IMODE(metadata.st_mode) & 0o077 == 0
            )
        except (OSError, AttributeError):
            lock_safe = False

    pending = counts.get("PENDING", 0)
    awaiting = counts.get("AWAITING_RECONCILIATION", 0)
    unresolved = pending + awaiting
    return {
        "mode": "PAPER_ADMISSION_STATUS",
        # The coordinator can be locally healthy while the full admission
        # runtime is still not connected to either engine. Never collapse
        # those two distinct facts into a green overall status.
        "status": "degraded",
        "coordinator_status": "healthy" if lock_safe and unresolved == 0 else "degraded",
        "integration_status": "not_integrated",
        "available": True,
        "reason_code": (
            "admission_lock_missing_or_unsafe" if not lock_safe
            else "runtime_not_integrated_into_engines"
        ),
        "coordinator_database_verified": True,
        "coordinator_schema_verified": True,
        "admission_lock_file_present": lock_present,
        "admission_lock_file_safe": lock_safe,
        "admission_lock_parent_safe": lock_parent_safe,
        "pending_count": pending,
        "awaiting_reconciliation_count": awaiting,
        "unresolved_count": unresolved,
        "reconciled_count": counts.get("RECONCILED", 0),
        "released_count": counts.get("RELEASED", 0),
        "runtime_integrated_into_event_engine": False,
        "runtime_integrated_into_perps_engine": False,
        "order_admission_allowed": False,
        "live_execution_enabled": False,
        "execution": "none",
    }
