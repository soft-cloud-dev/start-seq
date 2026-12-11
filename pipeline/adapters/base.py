"""Base adapter contract for START SEQ social distribution."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Optional


@dataclass(frozen=True)
class PublishResult:
    """Normalized outcome returned by a platform adapter."""

    status: str  # published | uncertain | failed
    platform_post_id: Optional[str] = None
    platform_url: Optional[str] = None
    error: Optional[str] = None


class PlatformAdapter(ABC):
    """Abstract interface implemented by each isolated platform adapter."""

    platform: str

    @abstractmethod
    def validate_payload(self, payload_text: str, assets: list[str] | None = None) -> list[str]:
        """Validate platform-specific constraints before dispatch."""

    @abstractmethod
    def publish(self, idempotency_key: str, payload_text: str, assets: list[str] | None = None) -> PublishResult:
        """Publish to the remote platform API."""

    @abstractmethod
    def reconcile(self, idempotency_key: str, context: dict[str, Any]) -> PublishResult:
        """Query the platform API to resolve an uncertain delivery."""
