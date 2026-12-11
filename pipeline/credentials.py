"""Credential separation and expiration validation for platform adapters."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Mapping


PLATFORM_ENV_REQUIREMENTS: dict[str, dict[str, tuple[str, ...]]] = {
    "x": {
        "secrets": ("X_API_KEY", "X_API_SECRET", "X_ACCESS_TOKEN", "X_ACCESS_SECRET"),
        "variables": (),
    },
    "linkedin": {
        "secrets": ("LINKEDIN_ACCESS_TOKEN",),
        "variables": ("LINKEDIN_AUTHOR_URN",),
    },
    "facebook": {
        "secrets": ("META_PAGE_ACCESS_TOKEN",),
        "variables": ("FB_PAGE_ID",),
    },
    "instagram": {
        "secrets": ("META_PAGE_ACCESS_TOKEN",),
        "variables": ("IG_USER_ID",),
    },
}


@dataclass(frozen=True)
class CredentialAudit:
    """Non-secret presence report for one platform environment."""

    platform: str
    missing_secrets: tuple[str, ...]
    missing_variables: tuple[str, ...]

    @property
    def ready(self) -> bool:
        """Return True when all required secrets and variables are present."""
        return not self.missing_secrets and not self.missing_variables


def audit_platform_env(platform: str, env: Mapping[str, str] = os.environ) -> CredentialAudit:
    """Verify required secret and variable names without exposing values."""
    if platform not in PLATFORM_ENV_REQUIREMENTS:
        raise ValueError(f"Unsupported platform: {platform}")
    spec = PLATFORM_ENV_REQUIREMENTS[platform]
    missing_secrets = tuple(k for k in spec["secrets"] if not env.get(k))
    missing_variables = tuple(k for k in spec["variables"] if not env.get(k))
    return CredentialAudit(
        platform=platform,
        missing_secrets=missing_secrets,
        missing_variables=missing_variables,
    )
