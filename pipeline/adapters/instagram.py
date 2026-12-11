"""Instagram carousel adapter scaffold (enforces JPEG asset format)."""

from __future__ import annotations

from typing import Any

from pipeline.adapters.base import PlatformAdapter, PublishResult


class InstagramAdapter(PlatformAdapter):
    """Adapter for Meta Instagram Graph API carousel posts."""

    platform = "instagram"

    def validate_payload(self, payload_text: str, assets: list[str] | None = None) -> list[str]:
        errors: list[str] = []
        if not payload_text.strip():
            errors.append("Instagram caption payload is empty")
        if assets is not None:
            for asset in assets:
                if not asset.lower().endswith((".jpg", ".jpeg")):
                    errors.append(f"Instagram API requires JPEG assets, got: {asset}")
        return errors

    def publish(self, idempotency_key: str, payload_text: str, assets: list[str] | None = None) -> PublishResult:
        raise NotImplementedError("Instagram Graph API container publishing verification pending.")

    def reconcile(self, idempotency_key: str, context: dict[str, Any]) -> PublishResult:
        raise NotImplementedError("Instagram Graph API container reconciliation pending.")
