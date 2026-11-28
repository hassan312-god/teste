"""Lecture du bloc YAML de SOURCES.md, validation des licences, telechargement et SHA-256."""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import yaml

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.common import ROOT, get_logger, load_config, sha256_bytes  # noqa: E402

log = get_logger("fetch")

REQUIRED_KEYS = (
    "id",
    "name",
    "spdx_license",
    "url",
    "sample_download_url",
    "format",
    "languages",
    "attribution_required",
    "share_alike",
    "commercial_use",
    "verified_at",
)


def parse_sources(md_path: Path) -> list[dict[str, Any]]:
    text = md_path.read_text(encoding="utf-8")
    match = re.search(r"```yaml\s*\n(.*?)```", text, re.DOTALL)
    if not match:
        raise ValueError(f"Aucun bloc yaml dans {md_path}")
    data = yaml.safe_load(match.group(1))
    sources = data.get("sources") if isinstance(data, dict) else None
    if not isinstance(sources, list) or not sources:
        raise ValueError("Bloc yaml sans liste 'sources'")
    ids: set[str] = set()
    for src in sources:
        missing = [k for k in REQUIRED_KEYS if k not in src]
        if missing:
            raise ValueError(f"Source {src.get('id')} : cles manquantes {missing}")
        if src["id"] in ids:
            raise ValueError(f"Identifiant duplique : {src['id']}")
        ids.add(src["id"])
    return sources


def validate_licenses(sources: list[dict[str, Any]], allowed: list[str]) -> list[str]:
    return [
        f"{s['id']}: licence '{s['spdx_license']}' non autorisee"
        for s in sources
        if s["spdx_license"] not in allowed
    ]


def select_sources(
    sources: list[dict[str, Any]], cfg: dict[str, Any]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    disabled = cfg.get("disabled_sources", {})
    enabled = [s for s in sources if s["id"] not in disabled]
    off = [s for s in sources if s["id"] in disabled]
    return enabled, off


def robots_allows(url: str, user_agent: str, timeout: int) -> bool:  # pragma: no cover
    parsed = urlparse(url)
    rp = RobotFileParser()
    rp.set_url(f"{parsed.scheme}://{parsed.netloc}/robots.txt")
    try:
        import socket

        socket.setdefaulttimeout(timeout)
        rp.read()
    except Exception:
        return False  # prudence : en cas de doute, ne pas telecharger
    return rp.can_fetch(user_agent, url)


def download(
    url: str, dest: Path, *, timeout: int, max_bytes: int, user_agent: str
) -> tuple[str, int]:
    if urlparse(url).scheme != "https":
        raise ValueError(f"Seul https est autorise : {url}")
    req = urllib.request.Request(url, headers={"User-Agent": user_agent})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data: bytes = resp.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError(f"Reponse > {max_bytes} octets : {url}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return sha256_bytes(data), len(data)


def fetch_all(cfg: dict[str, Any], sources: list[dict[str, Any]], raw_dir: Path) -> dict[str, Any]:
    fcfg = cfg["fetch"]
    enabled, off = select_sources(sources, cfg)
    entries: list[dict[str, Any]] = []
    for src in enabled:
        entry: dict[str, Any] = {
            "id": src["id"],
            "spdx_license": src["spdx_license"],
            "url": src["sample_download_url"],
        }
        try:
            if fcfg["respect_robots"] and not robots_allows(
                src["sample_download_url"], fcfg["user_agent"], fcfg["timeout_s"]
            ):
                entry["status"] = "blocked_by_robots"
            else:
                sha, size = download(
                    src["sample_download_url"],
                    raw_dir / f"{src['id']}.raw",
                    timeout=fcfg["timeout_s"],
                    max_bytes=fcfg["max_bytes"],
                    user_agent=fcfg["user_agent"],
                )
                entry.update(status="ok", sha256=sha, bytes=size)
        except Exception as exc:
            entry.update(status="error", error=type(exc).__name__)
        log.info("fetch", extra={"ctx": {"source": src["id"], "status": entry["status"]}})
        entries.append(entry)
    manifest = {
        "fetched": entries,
        "skipped": [{"id": s["id"], "reason": cfg["disabled_sources"][s["id"]]} for s in off],
    }
    raw_dir.mkdir(parents=True, exist_ok=True)
    (raw_dir / "fetch_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8"
    )
    return manifest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=ROOT / "configs" / "pipeline.yaml")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    sources = parse_sources(ROOT / cfg["paths"]["sources_md"])
    errors = validate_licenses(sources, cfg["allowed_licenses"])
    if errors:
        for e in errors:
            log.error(e)
        return 2
    manifest = fetch_all(cfg, sources, ROOT / cfg["paths"]["raw_dir"])
    return 0 if all(e["status"] == "ok" for e in manifest["fetched"]) else 1


if __name__ == "__main__":
    sys.exit(main())