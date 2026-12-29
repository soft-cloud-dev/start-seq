"""Idempotent publication dispatcher using the persistent ledger."""

from __future__ import annotations

import fcntl
import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator, Callable

from pipeline.adapters.base import PlatformAdapter

DISPATCHABLE_RECEIPT_STATUSES = frozenset({"pending", "failed"})
TERMINAL_OR_HOLD_STATUSES = frozenset({"published", "reconciled", "uncertain", "dispatching", "skipped"})


class EditionLockError(RuntimeError):
    """Raised when another runner already holds the lock for an edition."""


@contextmanager
def acquire_edition_lock(lock_path: Path) -> Iterator[None]:
    """Acquire an exclusive non-blocking file lock to prevent concurrent dispatches."""
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    handle = lock_path.open("a+", encoding="utf-8")
    try:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise EditionLockError(f"Concurrent dispatch locked: {lock_path}") from exc
        yield
    finally:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        finally:
            handle.close()


def load_receipt(path: Path) -> dict[str, Any]:
    """Read a platform dispatch receipt JSON file."""
    return json.loads(path.read_text(encoding="utf-8"))


def save_receipt(path: Path, receipt: dict[str, Any]) -> None:
    """Atomically persist a platform dispatch receipt JSON file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".receipt-", suffix=".json", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(receipt, handle, indent=2)
            handle.write("\n")
        os.replace(tmp_name, path)
    except BaseException:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def can_dispatch(receipt: dict[str, Any]) -> bool:
    """Allow dispatch only when receipt is pending/failed and not uncertain/published."""
    return receipt.get("status") in DISPATCHABLE_RECEIPT_STATUSES


def compute_edition_status(receipts: list[dict[str, Any]]) -> str:
    """Derive aggregate edition status from per-platform delivery receipts."""
    statuses = {r.get("status") for r in receipts}
    if "uncertain" in statuses:
        return "uncertain"
    if statuses <= {"published", "reconciled", "skipped"}:
        return "published"
    if statuses & {"published", "reconciled"} and statuses & {"failed", "pending"}:
        return "partially_published"
    if "failed" in statuses:
        return "failed"
    return "pending"


def dispatch_platform(
    adapter: PlatformAdapter,
    receipt_path: Path,
    payload_text: str,
    now_iso: str,
    assets: list[str] | None = None,
    checkpoint: Callable[[], None] | None = None,
) -> dict[str, Any]:
    """Execute one idempotent platform dispatch and update its receipt."""
    receipt = load_receipt(receipt_path)
    if not can_dispatch(receipt):
        return receipt

    validation_errors = adapter.validate_payload(payload_text, assets)
    if validation_errors:
        receipt["status"] = "failed"
        receipt["last_error"] = "; ".join(validation_errors)
        save_receipt(receipt_path, receipt)
        return receipt

    receipt["status"] = "dispatching"
    receipt["attempts"] = int(receipt.get("attempts", 0)) + 1
    save_receipt(receipt_path, receipt)

    if checkpoint:
        checkpoint()
    result = adapter.publish(receipt["idempotency_key"], payload_text, assets)
    receipt["status"] = result.status
    receipt["platform_post_id"] = result.platform_post_id
    receipt["platform_url"] = result.platform_url
    receipt["last_error"] = result.error
    receipt["dispatched_at"] = now_iso
    save_receipt(receipt_path, receipt)
    return receipt
