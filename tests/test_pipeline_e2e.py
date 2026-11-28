import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from scripts.common import ROOT, sha256_file
from scripts.run_pipeline import run

MARKERS = [
    "jean.dupont@example.org",
    "06 12 34 56 78",
    "FR14 2004 1010 0505 0001 3M02 606",
    "4111 1111 1111 1111",
    "1 85 05 78 006 084 91",
    "192.168.10.25",
]
PRESERVED = ["2026-11-28", "12:30:45", "4111 1111 1111 1112"]


def _check(out: Path, cfg: dict[str, Any]) -> dict[str, Any]:
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    data = out / manifest["dataset_file"]
    raw = data.read_text(encoding="utf-8")
    lines = [json.loads(x) for x in raw.splitlines()]
    assert manifest["rows"] == len(lines) > 0
    assert manifest["dataset_sha256"] == sha256_file(data)
    assert all(r["spdx_license"] in cfg["allowed_licenses"] for r in lines)
    assert sum(s["rows"] for s in manifest["sources"].values()) == len(lines)
    for marker in MARKERS:
        assert marker not in raw
    for keep in PRESERVED:
        assert keep in raw
    return manifest


def test_cli_sample_end_to_end(tmp_path: Path, cfg: dict[str, Any]) -> None:
    proc = subprocess.run(
        [sys.executable, "scripts/run_pipeline.py", "--sample", "--output", str(tmp_path)],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )
    assert proc.returncode == 0, proc.stderr
    for marker in MARKERS:  # aucune PII dans les journaux non plus
        assert marker not in proc.stdout + proc.stderr
    manifest = _check(tmp_path, cfg)
    st = manifest["stats"]
    assert st["input_rows"] == 11
    assert st["dropped"] == {
        "language_not_allowed": 1, "source_disabled": 1, "too_short": 1, "unknown_source": 1,
    }
    assert st["exact_duplicates"] == 1 and st["near_duplicates"] == 1
    assert st["output_rows"] == manifest["rows"] == 5
    assert set(st["pii_findings"]) == {
        "EMAIL", "PHONE", "IBAN", "CREDIT_CARD", "FR_NIR", "IPV4",
    }


def test_in_process_and_deterministic(
    tmp_path: Path, config_path: Path, cfg: dict[str, Any]
) -> None:
    m1 = run(config_path, None, tmp_path / "a", sample=True)
    m2 = run(config_path, None, tmp_path / "b", sample=True)
    _check(tmp_path / "a", cfg)
    assert m1 == m2
    assert (tmp_path / "a" / "dataset.jsonl").read_bytes() == (
        tmp_path / "b" / "dataset.jsonl"
    ).read_bytes()