"""Reconciliation workflow for uncertain platform deliveries."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pipeline.adapters.base import PlatformAdapter
from pipeline.publish import load_receipt, save_receipt


def find_uncertain_receipts(ledger_root: Path) -> list[Path]:
    """Locate all ledger receipt files currently in 'uncertain' state."""
    uncertain: list[Path] = []
    for receipt_path in sorted(ledger_root.glob("*/*/*.json")):
        receipt = load_receipt(receipt_path)
        if receipt.get("status") in ("dispatching", "uncertain"):
            uncertain.append(receipt_path)
    return uncertain


def reconcile_receipt(
    adapter: PlatformAdapter,
    receipt_path: Path,
    now_iso: str,
) -> dict[str, Any]:
    """Query the remote platform for an uncertain delivery without creating duplicates."""
    receipt = load_receipt(receipt_path)
    if receipt.get("status") != "uncertain":
        return receipt

    result = adapter.reconcile(
        receipt["idempotency_key"],
        {"payload_digest": receipt.get("payload_digest"), "edition_id": receipt.get("edition_id")},
    )
    if result.status == "published":
        receipt["status"] = "reconciled"
        receipt["platform_post_id"] = result.platform_post_id
        receipt["platform_url"] = result.platform_url
        receipt["reconciled_at"] = now_iso
        receipt["last_error"] = None
    elif result.status == "failed":
        receipt["status"] = "failed"
        receipt["reconciled_at"] = now_iso
        receipt["last_error"] = result.error

    save_receipt(receipt_path, receipt)
    return receipt
