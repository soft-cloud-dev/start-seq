"""Facebook Page adapter scaffold."""

from __future__ import annotations

from typing import Any

from pipeline.adapters.base import PlatformAdapter, PublishResult


class FacebookAdapter(PlatformAdapter):
    """Adapter for Meta Facebook Page posts."""

    platform = "facebook"

    def validate_payload(self, payload_text: str, assets: list[str] | None = None) -> list[str]:
        if not payload_text.strip():
            return ["Facebook payload is empty"]
        return []

    def publish(self, idempotency_key: str, payload_text: str, assets: list[str] | None = None) -> PublishResult:
        raise NotImplementedError("Meta Page token permissions and asset assignment verification pending.")

    def reconcile(self, idempotency_key: str, context: dict[str, Any]) -> PublishResult:
        raise NotImplementedError("Facebook Graph API reconciliation query pending.")
