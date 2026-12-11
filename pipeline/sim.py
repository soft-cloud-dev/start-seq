"""Isolated end-to-end simulation of all four START SEQ publishing layers."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import jsonschema

from pipeline.adapters.base import PlatformAdapter, PublishResult
from pipeline.adapters.facebook import FacebookAdapter
from pipeline.adapters.instagram import InstagramAdapter
from pipeline.adapters.linkedin import LinkedInAdapter
from pipeline.adapters.x import XAdapter
from pipeline.compile import compile_edition
from pipeline.credentials import PLATFORM_ENV_REQUIREMENTS, audit_platform_env
from pipeline.publish import (
    EditionLockError,
    acquire_edition_lock,
    compute_edition_status,
    dispatch_platform,
    load_receipt,
    save_receipt,
)
from pipeline.reconcile import find_uncertain_receipts, reconcile_receipt
from pipeline.schedule import is_due_for_dispatch, resolve_publish_datetime
from pipeline.validate import REPO_ROOT, load_json, validate_repository

REAL_VALIDATORS: dict[str, PlatformAdapter] = {
    "x": XAdapter(),
    "linkedin": LinkedInAdapter(),
    "facebook": FacebookAdapter(),
    "instagram": InstagramAdapter(),
}


@dataclass
class SimulatedRemotePlatform:
    """In-memory remote platform state for verifying idempotency and reconciliation."""

    posts_by_platform: dict[str, list[dict[str, str]]] = field(
        default_factory=lambda: {"x": [], "linkedin": [], "facebook": [], "instagram": []}
    )

    def record_post(self, platform: str, idempotency_key: str) -> dict[str, str]:
        post_num = len(self.posts_by_platform[platform]) + 1
        post_id = f"sim-{platform}-{post_num:04d}"
        entry = {
            "idempotency_key": idempotency_key,
            "platform_post_id": post_id,
            "platform_url": f"https://sim.example/{platform}/posts/{post_id}",
        }
        self.posts_by_platform[platform].append(entry)
        return entry

    def find_by_key(self, platform: str, idempotency_key: str) -> dict[str, str] | None:
        for entry in self.posts_by_platform[platform]:
            if entry["idempotency_key"] == idempotency_key:
                return entry
        return None


class SimulatedAdapter(PlatformAdapter):
    """Mock adapter delegating payload validation to real adapters with fault injection."""

    def __init__(self, platform: str, remote: SimulatedRemotePlatform, mode: str = "ok") -> None:
        self.platform = platform
        self.remote = remote
        self.mode = mode
        self.calls = 0

    def validate_payload(self, payload_text: str, assets: list[str] | None = None) -> list[str]:
        return REAL_VALIDATORS[self.platform].validate_payload(payload_text, assets)

    def publish(self, idempotency_key: str, payload_text: str, assets: list[str] | None = None) -> PublishResult:
        self.calls += 1
        if self.mode == "transient_fail" and self.calls == 1:
            return PublishResult(status="failed", error="Simulated HTTP 503 Service Unavailable")
        if self.mode == "drop_after_accept":
            self.remote.record_post(self.platform, idempotency_key)
            return PublishResult(status="uncertain", error="Simulated socket timeout after remote accept")

        entry = self.remote.record_post(self.platform, idempotency_key)
        return PublishResult(
            status="published",
            platform_post_id=entry["platform_post_id"],
            platform_url=entry["platform_url"],
        )

    def reconcile(self, idempotency_key: str, context: dict[str, Any]) -> PublishResult:
        existing = self.remote.find_by_key(self.platform, idempotency_key)
        if existing:
            return PublishResult(
                status="published",
                platform_post_id=existing["platform_post_id"],
                platform_url=existing["platform_url"],
            )
        return PublishResult(status="failed", error="No remote post found during reconciliation")


def _synthetic_env(platform: str) -> tuple[dict[str, str], list[str]]:
    """Create isolated synthetic credentials per platform and return secret sentinels."""
    spec = PLATFORM_ENV_REQUIREMENTS[platform]
    env: dict[str, str] = {}
    sentinels: list[str] = []
    for secret_name in spec["secrets"]:
        sentinel = f"SIM_SECRET_{secret_name}_DO_NOT_LEAK"
        env[secret_name] = sentinel
        sentinels.append(sentinel)
    for var_name in spec["variables"]:
        env[var_name] = f"sim-{platform}-{var_name.lower()}"
    return env, sentinels


def run_simulation(repo_root: Path, output_dir: Path) -> dict[str, Any]:
    """Execute all four pipeline layers in an isolated sandbox directory."""
    edition_dir = repo_root / "editions/2026/001-terminal-console-shell"
    template_svg = repo_root / "templates/instagram.svg"
    ledger_dir = output_dir / "ledger/2026/START-SEQ-001"
    schemas_dir = repo_root / "schemas"

    # Layer 1: Editorial Validation
    editorial_errors = validate_repository(repo_root)
    if editorial_errors:
        raise RuntimeError(f"Layer 1 editorial validation failed: {editorial_errors}")

    # Layer 2: Deterministic Asset & Manifest Compilation
    manifest = compile_edition(
        edition_dir=edition_dir,
        template_path=template_svg,
        output_ledger_dir=ledger_dir,
        source_commit="sim-local-head",
        font_digest="sha256:pending",
        simulated=True,
    )
    manifest_schema = load_json(schemas_dir / "manifest.schema.json")
    jsonschema.validate(instance=manifest, schema=manifest_schema)

    # Layer 3: Distribution (Schedule, Credential Audit, Lock, Fault-Injected Dispatch)
    publish_at = resolve_publish_datetime("2026-12-14", "07:30:00", "Europe/Warsaw")
    now_warsaw = datetime.fromisoformat("2026-12-14T07:30:05+01:00")
    if not is_due_for_dispatch(publish_at, now=now_warsaw):
        raise RuntimeError("Schedule resolution failed for 07:30 Europe/Warsaw")

    all_sentinels: list[str] = []
    for platform in ("x", "linkedin", "facebook", "instagram"):
        env_map, sentinels = _synthetic_env(platform)
        all_sentinels.extend(sentinels)
        audit = audit_platform_env(platform, env_map)
        if not audit.ready:
            raise RuntimeError(f"Credential audit failed for {platform}: {audit}")

        receipt = {
            "schema_version": 1,
            "edition_id": "START-SEQ-001",
            "revision": 1,
            "platform": platform,
            "status": "pending",
            "idempotency_key": f"START-SEQ-001:r1:{platform}",
            "payload_digest": manifest["distribution"][platform]["payload_digest"],
            "platform_post_id": None,
            "platform_url": None,
            "dispatched_at": None,
            "reconciled_at": None,
            "last_error": None,
            "attempts": 0,
        }
        save_receipt(ledger_dir / f"{platform}.json", receipt)

    lock_path = output_dir / "locks/START-SEQ-001.lock"
    concurrent_blocked = False
    with acquire_edition_lock(lock_path):
        try:
            with acquire_edition_lock(lock_path):
                pass
        except EditionLockError:
            concurrent_blocked = True
    if not concurrent_blocked:
        raise RuntimeError("Concurrency lock failed to block overlapping dispatch")

    remote = SimulatedRemotePlatform()
    adapters = {
        "x": SimulatedAdapter("x", remote, mode="drop_after_accept"),
        "linkedin": SimulatedAdapter("linkedin", remote, mode="ok"),
        "facebook": SimulatedAdapter("facebook", remote, mode="transient_fail"),
        "instagram": SimulatedAdapter("instagram", remote, mode="ok"),
    }
    slide_jpegs = [str(p) for p in sorted((ledger_dir / "assets").glob("slide-*.jpg"))]
    payloads = {
        platform: (edition_dir / "social" / f"{platform}.md").read_text(encoding="utf-8")
        for platform in ("x", "linkedin", "facebook", "instagram")
    }

    # Run 1: Initial dispatch with fault injection
    with acquire_edition_lock(lock_path):
        for platform, adapter in adapters.items():
            assets = slide_jpegs if platform == "instagram" else None
            dispatch_platform(adapter, ledger_dir / f"{platform}.json", payloads[platform], now_warsaw.isoformat(), assets)

    run1_statuses = {p: load_receipt(ledger_dir / f"{p}.json")["status"] for p in adapters}
    run1_aggregate = compute_edition_status([load_receipt(ledger_dir / f"{p}.json") for p in adapters])

    # Run 2: Partial retry (must recover Facebook, skip LinkedIn/IG, and NOT retry uncertain X)
    retry_iso = "2026-12-14T07:35:00+01:00"
    with acquire_edition_lock(lock_path):
        for platform, adapter in adapters.items():
            assets = slide_jpegs if platform == "instagram" else None
            dispatch_platform(adapter, ledger_dir / f"{platform}.json", payloads[platform], retry_iso, assets)

    run2_statuses = {p: load_receipt(ledger_dir / f"{p}.json")["status"] for p in adapters}

    # Layer 4: Observation (Reconciliation, Schema Validation, Secret Leak Scan)
    uncertain_paths = find_uncertain_receipts(output_dir / "ledger")
    for path in uncertain_paths:
        platform = load_receipt(path)["platform"]
        reconcile_receipt(adapters[platform], path, "2026-12-14T08:00:00+01:00")

    final_receipts = {p: load_receipt(ledger_dir / f"{p}.json") for p in adapters}
    receipt_schema = load_json(schemas_dir / "receipt.schema.json")
    for receipt in final_receipts.values():
        jsonschema.validate(instance=receipt, schema=receipt_schema)

    final_aggregate = compute_edition_status(list(final_receipts.values()))

    # Verify zero secret leakage across all text artifacts in output_dir
    for artifact in output_dir.rglob("*"):
        if artifact.is_file() and artifact.suffix in {".json", ".yml", ".svg", ".md", ".txt"}:
            content = artifact.read_text(encoding="utf-8", errors="ignore")
            for sentinel in all_sentinels:
                if sentinel in content:
                    raise RuntimeError(f"Secret sentinel leaked in {artifact}")

    report = {
        "edition_id": "START-SEQ-001",
        "layer_1_editorial_errors": len(editorial_errors),
        "layer_2_compiled_jpegs": len(slide_jpegs),
        "layer_2_slide_digests": manifest["distribution"]["instagram"]["slide_digests"],
        "layer_3_concurrency_lock_blocked": concurrent_blocked,
        "layer_3_run1_statuses": run1_statuses,
        "layer_3_run1_aggregate": run1_aggregate,
        "layer_3_run2_statuses": run2_statuses,
        "layer_4_uncertain_found": [p.name for p in uncertain_paths],
        "layer_4_final_statuses": {p: r["status"] for p, r in final_receipts.items()},
        "layer_4_final_aggregate": final_aggregate,
        "layer_4_remote_post_counts": {p: len(posts) for p, posts in remote.posts_by_platform.items()},
        "layer_4_x_attempts": final_receipts["x"]["attempts"],
        "layer_4_secret_leak_detected": False,
    }
    (output_dir / "observation-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    """CLI entrypoint for simulated pipeline execution."""
    parser = argparse.ArgumentParser(description="Run START SEQ simulated 4-layer pipeline demo.")
    parser.add_argument("--output-dir", default="dist/sim-demo", help="Isolated sandbox output directory.")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    if not output_dir.is_absolute():
        output_dir = REPO_ROOT / output_dir

    report = run_simulation(REPO_ROOT, output_dir)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
