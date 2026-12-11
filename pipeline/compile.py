"""Deterministic asset and immutable publication manifest compiler."""

from __future__ import annotations

import hashlib
import html
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import yaml
from PIL import Image

from pipeline.schedule import resolve_publish_datetime
from pipeline.validate import load_yaml


def sha256_bytes(data: bytes) -> str:
    """Return prefixed SHA-256 digest for deterministic content addressing."""
    return f"sha256:{hashlib.sha256(data).hexdigest()}"


def sha256_file(path: Path) -> str:
    """Compute SHA-256 digest of a file."""
    return sha256_bytes(path.read_bytes())


def ensure_resvg_available() -> str:
    """Verify the pinned resvg renderer binary is installed before compilation."""
    resvg_path = shutil.which("resvg")
    if not resvg_path:
        raise RuntimeError("Deterministic renderer 'resvg' is not installed on PATH.")
    return resvg_path


def _parse_instagram_slides(instagram_md: Path) -> list[tuple[str, str]]:
    """Extract (slide_number, content) pairs from social/instagram.md."""
    slides: list[tuple[str, str]] = []
    for line in instagram_md.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\|\s*(\d{2})\s*\|\s*(.+?)\s*\|$", line)
        if match:
            slides.append((match.group(1), match.group(2).strip("` ")))
    if not slides:
        raise ValueError(f"No slide rows found in {instagram_md}")
    return slides


def render_instagram_slides_svg(
    edition_dir: Path,
    template_path: Path,
    output_dir: Path,
) -> list[Path]:
    """Instantiate one SVG file per Instagram carousel slide."""
    metadata = load_yaml(edition_dir / "metadata.yml")
    episode_num = metadata["id"].split("-")[-1]
    series = metadata["series"]
    accent = metadata.get("visual", {}).get("accent", "#A3F5C8")
    template = template_path.read_text(encoding="utf-8")
    slides = _parse_instagram_slides(edition_dir / "social" / "instagram.md")

    output_dir.mkdir(parents=True, exist_ok=True)
    rendered_svgs: list[Path] = []
    for slide_num, summary in slides:
        replacements = {
            "{{EPISODE_NUMBER}}": episode_num,
            "{{SLIDE_NUMBER}}": slide_num,
            "{{ACCENT_COLOR}}": accent,
            "{{SERIES}}": series,
            "{{DOMAIN}}": metadata["topics"][0].upper(),
            "{{SLIDE_HEADING}}": summary[:42],
            "{{SLIDE_LINE_1}}": metadata["title"],
            "{{SLIDE_LINE_2}}": f"START SEQ / {episode_num}",
            "{{SLIDE_LINE_3}}": "",
            "{{SLIDE_DIAGRAM_OR_CODE}}": summary,
        }
        svg_text = template
        for token, value in replacements.items():
            svg_text = svg_text.replace(token, html.escape(value, quote=False))
        svg_path = output_dir / f"slide-{slide_num}.svg"
        svg_path.write_text(svg_text, encoding="utf-8")
        rendered_svgs.append(svg_path)

    return rendered_svgs


def rasterize_svg_to_jpeg(svg_path: Path, jpeg_path: Path, simulated: bool = False) -> str:
    """Render an SVG to a 1080x1350 JPEG using resvg (prod) or rsvg-convert (simulated)."""
    jpeg_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_png = Path(tmpdir) / f"{svg_path.stem}.png"
        if not simulated:
            resvg_bin = ensure_resvg_available()
            subprocess.run([resvg_bin, str(svg_path), str(tmp_png)], check=True)
            renderer_version = "resvg"
        else:
            rsvg_bin = shutil.which("rsvg-convert")
            if not rsvg_bin:
                raise RuntimeError("Simulated mode requires 'rsvg-convert' on PATH.")
            subprocess.run(
                [rsvg_bin, "-w", "1080", "-h", "1350", str(svg_path), "-o", str(tmp_png)],
                check=True,
            )
            renderer_version = "simulated-rsvg-convert"

        with Image.open(tmp_png) as img:
            img.convert("RGB").save(jpeg_path, format="JPEG", quality=92)
    return renderer_version


def build_manifest_payload(
    edition_dir: Path,
    source_commit: str,
    renderer_version: str,
    font_digest: str,
    slide_digests: list[str] | None = None,
) -> dict[str, Any]:
    """Assemble an immutable manifest dictionary for an approved edition."""
    metadata = load_yaml(edition_dir / "metadata.yml")
    pub = metadata["publication"]
    publish_time = pub.get("time", "07:30:00")
    publish_at = resolve_publish_datetime(str(pub["date"]), publish_time, pub["timezone"]).isoformat()

    distribution: dict[str, Any] = {}
    for platform in ("x", "linkedin", "facebook", "instagram"):
        enabled = bool(metadata["platforms"].get(platform, False))
        social_path = edition_dir / "social" / f"{platform}.md"
        entry: dict[str, Any] = {
            "enabled": enabled,
            "payload_digest": sha256_file(social_path) if enabled and social_path.exists() else "sha256:pending",
        }
        if platform == "instagram":
            entry["asset_format"] = "jpeg"
            if slide_digests:
                entry["slide_digests"] = slide_digests
        distribution[platform] = entry

    return {
        "schema_version": 1,
        "edition": {
            "id": metadata["id"],
            "revision": metadata["revision"],
            "source_commit": source_commit,
            "content_digest": sha256_file(edition_dir / "index.md"),
        },
        "schedule": {
            "timezone": pub["timezone"],
            "publish_at": publish_at,
        },
        "distribution": distribution,
        "build": {
            "renderer": "resvg",
            "renderer_version": renderer_version,
            "font_digest": font_digest,
        },
    }


def compile_edition(
    edition_dir: Path,
    template_path: Path,
    output_ledger_dir: Path,
    source_commit: str,
    font_digest: str = "sha256:pending",
    simulated: bool = False,
) -> dict[str, Any]:
    """Compile Instagram JPEG slides and write a deterministic manifest.yml."""
    assets_dir = output_ledger_dir / "assets"
    svgs = render_instagram_slides_svg(edition_dir, template_path, assets_dir / "svg")
    slide_digests: list[str] = []
    renderer_version = "unpinned-dev"
    for svg_path in svgs:
        jpeg_path = assets_dir / f"{svg_path.stem}.jpg"
        renderer_version = rasterize_svg_to_jpeg(svg_path, jpeg_path, simulated=simulated)
        slide_digests.append(sha256_file(jpeg_path))

    manifest = build_manifest_payload(
        edition_dir=edition_dir,
        source_commit=source_commit,
        renderer_version=renderer_version,
        font_digest=font_digest,
        slide_digests=slide_digests,
    )
    output_ledger_dir.mkdir(parents=True, exist_ok=True)
    (output_ledger_dir / "manifest.yml").write_text(
        yaml.safe_dump(manifest, sort_keys=False),
        encoding="utf-8",
    )
    return manifest
