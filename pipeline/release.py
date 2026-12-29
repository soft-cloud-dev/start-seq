"""Plan and dispatch approved START SEQ editions from a trusted checkout."""
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import jsonschema
import yaml

from pipeline.adapters.facebook import FacebookAdapter
from pipeline.adapters.instagram import InstagramAdapter
from pipeline.adapters.linkedin import LinkedInAdapter
from pipeline.adapters.x import XAdapter
from pipeline.compile import compile_edition, sha256_bytes
from pipeline.credentials import audit_platform_env
from pipeline.publish import dispatch_platform, load_receipt, save_receipt
from pipeline.schedule import is_due_for_dispatch, resolve_publish_datetime
from pipeline.validate import load_json, load_yaml

ADAPTERS = {a.platform: a for a in (XAdapter(), LinkedInAdapter(), FacebookAdapter(), InstagramAdapter())}
STATE = Path("state")
TEMPLATE = Path("templates/instagram.svg")


def select(requested, now, preview=False):
    candidates = []
    for path in sorted(Path("editions").glob("*/*/metadata.yml")):
        m = load_yaml(path)
        if requested and requested != m["id"]:
            continue
        if m["status"] not in ("approved", "scheduled"):
            continue
        pub = m["publication"]
        due = resolve_publish_datetime(str(pub["date"]), pub.get("time", "07:30:00"), pub["timezone"])
        if not (requested and preview):
            if m["id"] == "START-SEQ-001" or not is_due_for_dispatch(due, now):
                continue
        candidates.append((path.parent, m))
    if len(candidates) > 1 or (requested and not candidates):
        raise ValueError("Expected one eligible edition. Check approval, ID and publication window.")
    return candidates[0] if candidates else None


def git(*args):
    return subprocess.check_output(["git", "-C", str(STATE), *args], text=True).strip()


def persist(relative, message):
    git("add", "--", str(relative))
    git("-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
        "commit", "-m", message)
    git("push", "origin", "HEAD:refs/heads/publication-ledger")
    return git("rev-parse", "HEAD")


def payload(folder, m, platform):
    if platform == "instagram":
        return f"⊂(◉‿◉)つ — {m['title']}\n\nSTART SEQ / {m['id'].split('-')[-1]}\n\n#{m['series']} #SystemsEngineering"
    return (folder / "social" / (platform + ".md")).read_text().strip()


def prepare(folder, m, output, source):
    manifest = compile_edition(folder, TEMPLATE, output, source)
    for name, entry in manifest["distribution"].items():
        if entry["enabled"]:
            entry["payload_digest"] = sha256_bytes(payload(folder, m, name).encode())
    jsonschema.validate(manifest, load_json(Path("schemas/manifest.schema.json")))
    (output / "manifest.yml").write_text(yaml.safe_dump(manifest, sort_keys=False))
    return manifest


def run(folder, m, platform, source, live):
    adapter = ADAPTERS[platform]
    eid = m["id"]
    if not m["platforms"].get(platform):
        raise ValueError("Disabled target")
    relative = Path("ledger") / folder.parent.name / eid
    target = STATE / relative
    receipt = target / (platform + ".json")
    key = f"{eid}:r{m['revision']}:{platform}"
    if receipt.exists():
        record = load_receipt(receipt)
        jsonschema.validate(record, load_json(Path("schemas/receipt.schema.json")))
        if (record["idempotency_key"], record["edition_id"], record["platform"], record["revision"]) != (
                key, eid, platform, m["revision"]):
            raise ValueError("Ledger identity mismatch")
        if live and record["status"] in ("published", "reconciled", "skipped"):
            print(key, record["status"])
            return
        if live and record["status"] != "pending":
            raise ValueError("Delivery held for operator review")
    else:
        record = dict(schema_version=1, edition_id=eid, revision=m["revision"], platform=platform,
                      status="pending", attempts=0, idempotency_key=key, payload_digest="sha256:pending")
    text = payload(folder, m, platform)
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp)
        previous = target / "manifest.yml"
        sealed = load_yaml(previous) if previous.exists() else None
        if sealed and sealed["edition"]["source_commit"] == "pending-compile":
            sealed = None
        manifest = prepare(folder, m, output, sealed["edition"]["source_commit"] if sealed else source)
        if sealed and sealed != manifest:
            raise ValueError("Sealed edition changed")
        digest = manifest["distribution"][platform]["payload_digest"]
        if record["payload_digest"] not in ("sha256:pending", digest):
            raise ValueError("Payload changed")
        slides = sorted((output / "assets").glob("slide-*.jpg")) if platform == "instagram" else []
        if not text or adapter.validate_payload(text, [str(p) for p in slides]):
            raise ValueError("Invalid publication payload")
        if not live:
            print("Preview", key, digest, len(slides), "slides")
            return
        audit = audit_platform_env(platform)
        if not audit.ready:
            raise ValueError(f"Missing environment settings: {audit.missing_secrets + audit.missing_variables}")
        if git("ls-remote", "origin", "refs/heads/main").split()[0] != source:
            raise ValueError("Stale workflow source")
        target.mkdir(parents=True, exist_ok=True)
        previous.write_bytes((output / "manifest.yml").read_bytes())
        for slide in slides:
            (target / "assets").mkdir(exist_ok=True)
            (target / "assets" / slide.name).write_bytes(slide.read_bytes())
        record["payload_digest"] = digest
        save_receipt(receipt, record)
        assets = []

        def checkpoint():
            commit = persist(relative, "Reserve " + key)
            base = f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/{commit}"
            assets.extend(f"{base}/{relative}/assets/{p.name}" for p in slides)

        result = dispatch_platform(adapter, receipt, text, datetime.now(timezone.utc).isoformat(),
                                   assets, checkpoint=checkpoint)
        persist(relative, key + " " + result["status"])
        print(key, result["status"], result.get("platform_post_id"))
        if result["status"] != "published":
            raise RuntimeError("Review delivery before retrying")


def main():
    mode = sys.argv[1]
    requested = os.getenv("EDITION_ID", "").strip()
    live = os.getenv("LIVE") == "true" and mode != "compile"
    selected = select(requested, datetime.now(timezone.utc), preview=not live)
    if mode == "plan":
        targets = [p for p in ADAPTERS if selected and selected[1]["platforms"].get(p)]
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            print("targets=" + json.dumps(targets), file=out)
            print("edition=" + (selected[1]["id"] if selected else ""), file=out)
        return
    if not requested or not selected:
        raise ValueError("Explicit edition required")
    if mode == "compile":
        prepare(*selected, Path("dist") / requested, os.environ["GITHUB_SHA"])
    else:
        run(*selected, mode, os.environ["GITHUB_SHA"], live)


if __name__ == "__main__":
    main()
