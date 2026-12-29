from __future__ import annotations

from typing import Any

from pipeline.adapters.http import send
from pipeline.adapters.base import PlatformAdapter, PublishResult
from pipeline.validate import X_MAX_WEIGHTED_CHARS, weighted_x_length


class XAdapter(PlatformAdapter):
    """Adapter for X.com posts."""

    platform = "x"

    def validate_payload(self, payload_text: str, assets: list[str] | None = None) -> list[str]:
        length = weighted_x_length(payload_text.strip())
        if length > X_MAX_WEIGHTED_CHARS:
            return [f"X payload weighted length {length} exceeds {X_MAX_WEIGHTED_CHARS}"]
        return []

    def publish(self, idempotency_key: str, payload_text: str, assets: list[str] | None = None) -> PublishResult:
        return send(self.platform, payload_text, assets)

    def reconcile(self, idempotency_key: str, context: dict[str, Any]) -> PublishResult:
        return PublishResult("uncertain", error="Operator verification required")
