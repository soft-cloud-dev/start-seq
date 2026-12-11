"""Baseline tests for START SEQ schemas, editorial validation, scheduling, and adapters."""

from datetime import datetime
from pathlib import Path

from pipeline.adapters.instagram import InstagramAdapter
from pipeline.credentials import audit_platform_env
from pipeline.publish import can_dispatch
from pipeline.schedule import is_due_for_dispatch, resolve_publish_datetime
from pipeline.validate import REPO_ROOT, validate_repository, weighted_x_length


def test_repository_validates_cleanly() -> None:
    assert validate_repository(REPO_ROOT) == []


def test_x_weighted_length_counts_urls_and_ascii() -> None:
    sample = Path(REPO_ROOT / "editions/2026/001-terminal-console-shell/social/x.md").read_text(encoding="utf-8")
    assert weighted_x_length(sample) <= 280
    assert weighted_x_length("https://example.com/a/very/long/path") == 23


def test_schedule_warsaw_recovery_window() -> None:
    publish_at = resolve_publish_datetime("2026-12-14", "07:30:00", "Europe/Warsaw")
    assert is_due_for_dispatch(publish_at, now=datetime.fromisoformat("2026-12-14T07:30:00+01:00"))
    assert is_due_for_dispatch(publish_at, now=datetime.fromisoformat("2026-12-14T10:00:00+01:00"))
    assert not is_due_for_dispatch(publish_at, now=datetime.fromisoformat("2026-12-14T07:29:59+01:00"))


def test_uncertain_receipt_blocks_blind_retry() -> None:
    assert can_dispatch({"status": "pending"})
    assert can_dispatch({"status": "failed"})
    assert not can_dispatch({"status": "uncertain"})
    assert not can_dispatch({"status": "published"})


def test_instagram_adapter_requires_jpeg_assets() -> None:
    adapter = InstagramAdapter()
    assert adapter.validate_payload("caption", ["slide-01.jpg"]) == []
    errors = adapter.validate_payload("caption", ["slide-01.png"])
    assert errors and "JPEG" in errors[0]


def test_credential_audit_reports_missing_without_leaking() -> None:
    audit = audit_platform_env("linkedin", {"LINKEDIN_AUTHOR_URN": "urn:li:organization:123"})
    assert not audit.ready
    assert audit.missing_secrets == ("LINKEDIN_ACCESS_TOKEN",)
    assert audit.missing_variables == ()
