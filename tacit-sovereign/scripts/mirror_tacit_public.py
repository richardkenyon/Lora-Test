#!/usr/bin/env python3
"""Refresh public Tacit Intelligence snapshots listed in archive/tacit/manifest.yaml."""

from __future__ import annotations

import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import httpx
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFEST = REPO_ROOT / "archive" / "tacit" / "manifest.yaml"

FRONT_MATTER = """---
source_url: {url}
fetched_at: {fetched_at}
content_type: {content_type}
note: >
  Public snapshot archived for research and comparison with our local SLM experiment.
  © Tacit Intelligence. Not affiliated — see archive/tacit/NOTICE.md.
---

"""


def fetch_markdown(url: str) -> str:
    """Fetch URL; prefer plain text from markdown-friendly endpoints."""
    headers = {"User-Agent": "tacit-sovereign-archive/1.0 (research mirror; +local)"}
    with httpx.Client(follow_redirects=True, timeout=60.0, headers=headers) as client:
        response = client.get(url)
        response.raise_for_status()
        text = response.text
    # Strip HTML if we got a page without markdown conversion
    if text.lstrip().startswith("<!"):
        text = re.sub(r"<script[^>]*>.*?</script>", "", text, flags=re.S | re.I)
        text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def archive_entry(entry: dict, fetched_at: str) -> None:
    url = entry["url"]
    rel_path = REPO_ROOT / entry["path"]
    rel_path.parent.mkdir(parents=True, exist_ok=True)
    content_type = entry.get("type", "public")
    body = fetch_markdown(url)
    rel_path.write_text(
        FRONT_MATTER.format(url=url, fetched_at=fetched_at, content_type=content_type) + body + "\n",
        encoding="utf-8",
    )
    print(f"OK  {rel_path.relative_to(REPO_ROOT)}")


def main() -> int:
    manifest = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    fetched_at = datetime.now(timezone.utc).isoformat()
    errors = 0
    for section in ("website", "docs", "articles"):
        for entry in manifest.get("sources", {}).get(section, []):
            try:
                archive_entry(entry, fetched_at)
            except Exception as exc:  # noqa: BLE001
                print(f"ERR {entry['path']}: {exc}", file=sys.stderr)
                errors += 1
    manifest["updated"] = fetched_at[:10]
    MANIFEST.write_text(yaml.dump(manifest, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
