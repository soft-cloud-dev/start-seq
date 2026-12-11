"""End-to-end integration tests for the simulated 4-layer START SEQ pipeline."""

from pathlib import Path

from PIL import Image

from pipeline.compile import compile_edition
from pipeline.sim import run_simulation
from pipeline.validate import REPO_ROOT


def test_deterministic_jpeg_compilation(tmp_path: Path) -> None:
    edition_dir = REPO_ROOT / "editions/2026/001-terminal-console-shell"
    template_svg = REPO_ROOT / "templates/instagram.svg"

    m1 = compile_edition(edition_dir, template_svg, tmp_path / "run1", source_commit="abc1234", simulated=True)
    m2 = compile_edition(edition_dir, template_svg, tmp_path / "run2", source_commit="abc1234", simulated=True)

    assert m1["edition"]["content_digest"] == m2["edition"]["content_digest"]
    assert m1["distribution"]["instagram"]["slide_digests"] == m2["distribution"]["instagram"]["slide_digests"]
    assert len(m1["distribution"]["instagram"]["slide_digests"]) == 5

    first_jpeg = tmp_path / "run1/assets/slide-01.jpg"
    with Image.open(first_jpeg) as img:
        assert img.format == "JPEG"
        assert img.size == (1080, 1350)


def test_full_four_layer_simulation_with_fault_recovery(tmp_path: Path) -> None:
    report = run_simulation(REPO_ROOT, tmp_path / "sim")

    assert report["layer_1_editorial_errors"] == 0
    assert report["layer_2_compiled_jpegs"] == 5
    assert report["layer_3_concurrency_lock_blocked"] is True
    assert report["layer_3_run1_statuses"] == {
        "x": "uncertain",
        "linkedin": "published",
        "facebook": "failed",
        "instagram": "published",
    }
    assert report["layer_3_run1_aggregate"] == "uncertain"
    assert report["layer_3_run2_statuses"] == {
        "x": "uncertain",
        "linkedin": "published",
        "facebook": "published",
        "instagram": "published",
    }
    assert report["layer_4_uncertain_found"] == ["x.json"]
    assert report["layer_4_final_statuses"] == {
        "x": "reconciled",
        "linkedin": "published",
        "facebook": "published",
        "instagram": "published",
    }
    assert report["layer_4_final_aggregate"] == "published"
    assert report["layer_4_remote_post_counts"] == {
        "x": 1,
        "linkedin": 1,
        "facebook": 1,
        "instagram": 1,
    }
    assert report["layer_4_x_attempts"] == 1
    assert report["layer_4_secret_leak_detected"] is False
