"""LinkedIn adapter scaffold (token expiration & organization eligibility checks pending)."""

from __future__ import annotations

from typing import Any

from pipeline.adapters.base import PlatformAdapter, PublishResult


class LinkedInAdapter(PlatformAdapter):
    """Adapter for LinkedIn posts."""

    platform = "linkedin"

    def validate_payload(self, payload_text: str, assets: list[str] | None = None) -> list[str]:
        if not payload_text.strip():
            return ["LinkedIn payload is empty"]
        return []

    def publish(self, idempotency_key: str, payload_text: str, assets: list[str] | None = None) -> PublishResult:
        raise NotImplementedError("LinkedIn API token verification pending.")

    def reconcile(self, idempotency_key: str, context: dict[str, Any]) -> PublishResult:
        raise NotImplementedError("LinkedIn API reconciliation query pending.")
