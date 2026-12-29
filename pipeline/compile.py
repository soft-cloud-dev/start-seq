"""Deterministic asset and immutable publication manifest compiler."""

from __future__ import annotations

import hashlib
import html
import re
import io
import textwrap
from importlib.metadata import version

import resvg_py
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


def fonts() -> list[Path]:
    root = Path(__file__).resolve().parents[1] / "node_modules/@expo-google-fonts"
    files = sorted(root.glob("*/400Regular/*.ttf"))
    if len(files) != 5:
        raise RuntimeError("Run npm ci --ignore-scripts to install locked fonts")
    return files


def _parse_instagram_slides(instagram_md: Path) -> list[tuple[str, str]]:
    """Extract (slide_number, content) pairs from social/instagram.md."""
    slides: list[tuple[str, str]] = []
    for line in instagram_md.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\|\s*(\d{2})\s*\|\s*(.+?)\s*\|$", line)
        if match:
            slides.append((match.group(1), match.group(2).strip("` ")))
    if [n for n, _ in slides] != ["01", "02", "03", "04", "05"]:
        raise ValueError(f"Expected slides 01 through 05 in {instagram_md}")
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
        summary = summary.replace("`", "").removeprefix("⊂(◉‿◉)つ — ")
        lines = [line for part in summary.split("<br>") for line in textwrap.wrap(part.strip(), 29)]
        if not 1 <= len(lines) <= 10:
            raise ValueError(f"Check copy length on slide {slide_num}")
        size = min(72, 1400 // max(map(len, lines)))
        step = min(120, size + 32, 690 // max(1, len(lines) - 1))
        start = 706 - (len(lines) - 1) * step // 2
        body = "".join(
            f'<text class="mono{" accent" if n == 0 else ""}" x="96" '
            f'y="{start+n*step}" font-size="{size}">{html.escape(line)}</text>'
            for n, line in enumerate(lines)
        )
        replacements = {
            "{{EPISODE_NUMBER}}": episode_num,
            "{{SLIDE_NUMBER}}": slide_num,
            "{{ACCENT_COLOR}}": accent,
            "{{SERIES}}": series,
            "{{DOMAIN}}": "Software Cloud",
        }
        svg_text = template.replace("{{BODY}}", body)
        for token, value in replacements.items():
            svg_text = svg_text.replace(token, html.escape(value, quote=False))
        svg_path = output_dir / f"slide-{slide_num}.svg"
        svg_path.write_text(svg_text, encoding="utf-8")
        rendered_svgs.append(svg_path)

    return rendered_svgs


def rasterize_svg_to_jpeg(svg_path: Path, jpeg_path: Path, simulated: bool = False) -> str:
    """Exercise the same pinned rasterizer in rehearsal and live builds."""
    jpeg_path.parent.mkdir(parents=True, exist_ok=True)
    data = resvg_py.svg_to_bytes(svg_string=svg_path.read_text(), skip_system_fonts=True,
                                 font_files=[str(f) for f in fonts()])
    with Image.open(io.BytesIO(data)) as img:
        if img.size != (1080, 1350):
            raise ValueError("Invalid carousel dimensions")
        img.convert("RGB").save(jpeg_path, format="JPEG", quality=92)
    return "resvg-py-" + version("resvg-py")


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
    font_digest = sha256_bytes("".join(map(sha256_file, fonts())).encode())
    assets_dir = output_ledger_dir / "assets"
    enabled = load_yaml(edition_dir / "metadata.yml")["platforms"].get("instagram")
    svgs = render_instagram_slides_svg(edition_dir, template_path, assets_dir / "svg") if enabled else []
    slide_digests: list[str] = []
    renderer_version = "resvg-py-" + version("resvg-py")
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
