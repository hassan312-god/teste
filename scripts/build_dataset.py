"""Ecriture du dataset JSONL et du manifeste reproductible (sans horodatage)."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from scripts.common import sha256_file, write_jsonl


def write_dataset(
    records: list[dict[str, Any]],
    out_dir: Path,
    cfg: dict[str, Any],
    sources_by_id: dict[str, dict[str, Any]],
    stats: dict[str, Any],
    hashes: dict[str, str],
) -> dict[str, Any]:
    ocfg = cfg["output"]
    if ocfg["format"] != "jsonl":
        raise ValueError(f"Format non supporte : {ocfg['format']}")
    allowed = set(cfg["allowed_licenses"])
    for rec in records:
        if rec["spdx_license"] not in allowed:
            raise ValueError(f"Licence interdite en sortie : {rec['spdx_license']}")
    out_dir.mkdir(parents=True, exist_ok=True)
    data_path = out_dir / ocfg["filename"]
    write_jsonl(data_path, records)
    per_source = Counter(r["source_id"] for r in records)
    manifest: dict[str, Any] = {
        "schema_version": "1.0",
        "dataset_file": ocfg["filename"],
        "dataset_sha256": sha256_file(data_path),
        "rows": len(records),
        "hashes": hashes,
        "sources": {
            sid: {
                "rows": n,
                "spdx_license": sources_by_id[sid]["spdx_license"],
                "attribution_required": sources_by_id[sid]["attribution_required"],
                "share_alike": sources_by_id[sid]["share_alike"],
                "url": sources_by_id[sid]["url"],
            }
            for sid, n in sorted(per_source.items())
        },
        "stats": stats,
    }
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return manifest