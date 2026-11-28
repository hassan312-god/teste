import urllib.request
from pathlib import Path
from typing import Any

import pytest

from scripts import fetch_sources as fs
from scripts.common import ROOT


class _Resp:
    def __init__(self, data: bytes) -> None:
        self._d = data

    def read(self, n: int = -1) -> bytes:
        return self._d if n < 0 else self._d[:n]

    def __enter__(self) -> "_Resp":
        return self

    def __exit__(self, *a: object) -> bool:
        return False


def test_real_sources_md_parses_and_licenses_allowed(cfg: dict[str, Any]) -> None:
    sources = fs.parse_sources(ROOT / cfg["paths"]["sources_md"])
    assert len(sources) >= 8
    assert fs.validate_licenses(sources, cfg["allowed_licenses"]) == []
    assert all(s["spdx_license"].upper() not in {"UNKNOWN", "NONE"} for s in sources)
    enabled, off = fs.select_sources(sources, cfg)
    assert {s["id"] for s in off} == set(cfg["disabled_sources"])
    assert enabled


def test_validate_rejects_forbidden_license(cfg: dict[str, Any]) -> None:
    bad = [{"id": "x", "spdx_license": "CC-BY-NC-4.0"}]
    assert fs.validate_licenses(bad, cfg["allowed_licenses"])


def test_parse_errors(tmp_path: Path) -> None:
    p = tmp_path / "s.md"
    p.write_text("pas de yaml", encoding="utf-8")
    with pytest.raises(ValueError):
        fs.parse_sources(p)
    p.write_text("```yaml\nsources:\n  - id: a\n```\n", encoding="utf-8")
    with pytest.raises(ValueError):
        fs.parse_sources(p)


def test_download_and_fetch_all(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, cfg: dict[str, Any]
) -> None:
    monkeypatch.setattr(urllib.request, "urlopen", lambda req, timeout: _Resp(b"hello"))
    monkeypatch.setattr(fs, "robots_allows", lambda *a, **k: True)
    sha, size = fs.download(
        "https://example.org/x", tmp_path / "x.raw", timeout=1, max_bytes=10, user_agent="t"
    )
    assert size == 5 and len(sha) == 64
    with pytest.raises(ValueError):
        fs.download("http://example.org/x", tmp_path / "y", timeout=1, max_bytes=10, user_agent="t")
    with pytest.raises(ValueError):
        fs.download("https://example.org/x", tmp_path / "y", timeout=1, max_bytes=2, user_agent="t")
    sources = fs.parse_sources(ROOT / cfg["paths"]["sources_md"])
    manifest = fs.fetch_all(cfg, sources, tmp_path / "raw")
    assert all(e["status"] == "ok" for e in manifest["fetched"])
    assert (tmp_path / "raw" / "fetch_manifest.json").is_file()