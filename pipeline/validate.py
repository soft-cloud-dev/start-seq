"""Editorial, schema, and platform-payload validation for START SEQ."""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import jsonschema
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
URL_PATTERN = re.compile(r"https?://\S+")
X_MAX_WEIGHTED_CHARS = 280


def load_json(path: Path) -> Any:
    """Load and parse a JSON file."""
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_yaml(path: Path) -> Any:
    """Load and parse a YAML file safely."""
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def normalize_yaml_dates(obj: Any) -> Any:
    """Convert PyYAML date objects to ISO-8601 strings for JSON Schema checks."""
    if isinstance(obj, dict):
        return {k: normalize_yaml_dates(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [normalize_yaml_dates(item) for item in obj]
    if hasattr(obj, "isoformat"):
        return obj.isoformat()
    return obj


def weighted_x_length(text: str) -> int:
    """Estimate X post weighted character count (URLs=23, ASCII/Latin=1, wide/emoji=2)."""
    without_urls = URL_PATTERN.sub("", text)
    url_count = len(URL_PATTERN.findall(text))
    weight = url_count * 23
    for ch in without_urls:
        code = ord(ch)
        if code <= 0x10FF or (0x2000 <= code <= 0x200D) or (0x2010 <= code <= 0x201F) or (0x2032 <= code <= 0x2037):
            weight += 1
        else:
            weight += 2
    return weight


def validate_edition_dir(edition_dir: Path, edition_schema: dict[str, Any]) -> list[str]:
    """Validate one edition directory against schema and required companion files."""
    errors: list[str] = []
    metadata_path = edition_dir / "metadata.yml"
    if not metadata_path.exists():
        return [f"Missing metadata.yml in {edition_dir}"]

    metadata = normalize_yaml_dates(load_yaml(metadata_path))
    try:
        jsonschema.validate(instance=metadata, schema=edition_schema)
    except jsonschema.ValidationError as exc:
        errors.append(f"{metadata_path}: {exc.message}")
        return errors

    for required_file in ("index.md", "evidence.md", "diagram.svg"):
        candidate = edition_dir / required_file
        if not candidate.exists():
            errors.append(f"Missing {required_file} in {edition_dir}")

    diagram_path = edition_dir / "diagram.svg"
    if diagram_path.exists():
        try:
            ET.parse(diagram_path)
        except ET.ParseError as exc:
            errors.append(f"{diagram_path}: invalid SVG XML ({exc})")

    for platform, enabled in metadata["platforms"].items():
        if not enabled:
            continue
        social_file = edition_dir / "social" / f"{platform}.md"
        if not social_file.exists():
            errors.append(f"Missing enabled social adaptation: {social_file}")
            continue
        if platform == "x":
            text = social_file.read_text(encoding="utf-8").strip()
            wlen = weighted_x_length(text)
            if wlen > X_MAX_WEIGHTED_CHARS:
                errors.append(f"{social_file}: weighted X length {wlen} exceeds {X_MAX_WEIGHTED_CHARS}")

    return errors


def validate_ledger(repo_root: Path, manifest_schema: dict[str, Any], receipt_schema: dict[str, Any]) -> list[str]:
    """Validate all manifests and receipts under ledger/."""
    errors: list[str] = []
    ledger_root = repo_root / "ledger"
    if not ledger_root.exists():
        return errors

    for manifest_path in sorted(ledger_root.glob("*/*/manifest.yml")):
        manifest = normalize_yaml_dates(load_yaml(manifest_path))
        try:
            jsonschema.validate(instance=manifest, schema=manifest_schema)
        except jsonschema.ValidationError as exc:
            errors.append(f"{manifest_path}: {exc.message}")

    for receipt_path in sorted(ledger_root.glob("*/*/*.json")):
        receipt = load_json(receipt_path)
        try:
            jsonschema.validate(instance=receipt, schema=receipt_schema)
        except jsonschema.ValidationError as exc:
            errors.append(f"{receipt_path}: {exc.message}")

    return errors


def validate_repository(repo_root: Path = REPO_ROOT) -> list[str]:
    """Run all editorial, schema, SVG, and ledger validations across the repository."""
    errors: list[str] = []
    schemas_dir = repo_root / "schemas"
    edition_schema = load_json(schemas_dir / "edition.schema.json")
    manifest_schema = load_json(schemas_dir / "manifest.schema.json")
    receipt_schema = load_json(schemas_dir / "receipt.schema.json")

    for editorial_yml in ("editorial/taxonomy.yml", "editorial/calendar.yml"):
        path = repo_root / editorial_yml
        if not path.exists():
            errors.append(f"Missing {editorial_yml}")
        else:
            load_yaml(path)

    edition_dirs = sorted((repo_root / "editions").glob("*/*"))
    if not edition_dirs:
        errors.append("No edition directories found under editions/")
    for edition_dir in edition_dirs:
        if edition_dir.is_dir():
            errors.extend(validate_edition_dir(edition_dir, edition_schema))

    errors.extend(validate_ledger(repo_root, manifest_schema, receipt_schema))
    return errors


def main() -> int:
    """CLI entrypoint for repository validation."""
    errors = validate_repository()
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print("START SEQ validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
