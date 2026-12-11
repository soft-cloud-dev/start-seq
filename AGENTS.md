---
description: Editorial, visual, and publishing pipeline invariants for the START SEQ repository.
---

# START SEQ Repository Rules

## Editorial & Visual System (`identity-system` `1.0.0-rc.4`)

- Follow `editorial/principles.md` and `editorial/taxonomy.yml` as the source of truth.
- Use the Software Cloud `1.0.0-rc.4` High Contrast dark palette for all SVGs and visual templates:
  - Surface: `#0B0F19` · Primary text: `#E8ECF4` · Secondary text: `#A3ADBF`
  - Monospace stack: `'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`
  - Pillar accents (`hc.dark.cutter`): `UNIX`/`triskelion` `#A3F5C8`, `NETWORK`/`path` `#E2D9FF`, `SYSTEM`/`pinwheel` `#FFE0A3`, `ARCHITECTURE`/`junction` `#FFD5D6`, `SECURITY`/`cross` `#B6E8FF`, `LANGUAGE`/`asterisk` `#9EE8FF`.
- Use plain-text `Software Cloud` endorsement while `pinwheel` corporate mark approval is on hold; do not embed unapproved logos.
- Reserve the Apple symbol (``) strictly for macOS-specific episodes.
- Verify shell commands, manual citations (`man`), and specifications before writing `evidence.md` or `index.md`; never fabricate command output.

## Git-Native Publishing Pipeline Invariants

- Keep canonical editorial metadata (`editions/*/*/metadata.yml`) free of operational post IDs and dispatch timestamps; record all manifests and delivery receipts under `ledger/<year>/<episode-id>/`.
- Treat `uncertain` delivery receipts as a hold state requiring reconciliation (`pipeline/reconcile.py`), never blind retry.
- Compile Instagram API assets as JPEG (not PNG) using pinned `resvg` and font assets.
- Validate X.com posts using weighted character length (`<= 280`), not raw UTF-8 character count.
- Keep secrets (`X_API_*`, `LINKEDIN_ACCESS_TOKEN`, `META_PAGE_ACCESS_TOKEN`) separated from non-secret identifiers (`LINKEDIN_AUTHOR_URN`, `FB_PAGE_ID`, `IG_USER_ID`) in isolated `publishing-*` GitHub Environments; never log credentials in manifests, receipts, or artifacts.

## Verification Gate

- After editing `editions/`, `editorial/`, `templates/`, `schemas/`, `ledger/`, or `pipeline/`, run:
  - `python3 -m pipeline.validate`
  - `python3 -m pytest -q`
