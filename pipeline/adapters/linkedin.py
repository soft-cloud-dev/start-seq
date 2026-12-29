from __future__ import annotations

from typing import Any

from pipeline.adapters.http import send
from pipeline.adapters.base import PlatformAdapter, PublishResult


class LinkedInAdapter(PlatformAdapter):
    """Adapter for LinkedIn posts."""

    platform = "linkedin"

    def validate_payload(self, payload_text: str, assets: list[str] | None = None) -> list[str]:
        if not payload_text.strip():
            return ["LinkedIn payload is empty"]
        return []

    def publish(self, idempotency_key: str, payload_text: str, assets: list[str] | None = None) -> PublishResult:
        return send(self.platform, payload_text, assets)

    def reconcile(self, idempotency_key: str, context: dict[str, Any]) -> PublishResult:
        return PublishResult("uncertain", error="Operator verification required")
