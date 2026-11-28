"""Orchestration : sources -> licences -> clean -> PII -> dedup -> dataset + manifeste."""

from __future__ import annotations

import argparse
import hashlib
import sys
from collections import Counter
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.build_dataset import write_dataset  # noqa: E402
from scripts.clean import clean_records  # noqa: E402
from scripts.common import ROOT, get_logger, load_config, read_jsonl, sha256_file  # noqa: E402
from scripts.dedup import deduplicate  # noqa: E402
from scripts.fetch_sources import parse_sources, validate_licenses  # noqa: E402
from scripts.pii_scrub import scrub  # noqa: E402

log = get_logger("pipeline")


def _resolve(p: str | Path) -> Path:
    path = Path(p)
    return path if path.is_absolute() else ROOT / path


def run(
    config_path: Path,
    input_path: Path | None = None,
    output_dir: Path | None = None,
    sample: bool = False,
) -> dict[str, Any]:
    cfg = load_config(config_path)
    paths = cfg["paths"]
    in_path = input_path or _resolve(paths["sample_input" if sample else "raw_dir"])
    if not in_path.is_file():
        raise FileNotFoundError(f"Entree JSONL introuvable : {in_path}")
    out_dir = output_dir or _resolve(paths["sample_output" if sample else "output_dir"])
    sources_md = _resolve(paths["sources_md"])

    sources = parse_sources(sources_md)
    errors = validate_licenses(sources, cfg["allowed_licenses"])
    if errors:
        raise ValueError("; ".join(errors))
    by_id = {s["id"]: s for s in sources}
    disabled = cfg.get("disabled_sources", {})

    raw = read_jsonl(in_path)
    stats: dict[str, Any] = {"input_rows": len(raw)}
    dropped: Counter[str] = Counter()

    admitted: list[dict[str, Any]] = []
    for rec in raw:
        sid = rec.get("source_id")
        if sid in disabled:
            dropped["source_disabled"] += 1
        elif sid not in by_id:
            dropped["unknown_source"] += 1
        else:
            admitted.append({"text": rec.get("text", ""), "source_id": sid})

    cleaned, clean_dropped = clean_records(admitted, cfg)
    dropped.update(clean_dropped)

    pii_counts: Counter[str] = Counter()
    scrubbed: list[dict[str, Any]] = []
    for rec in cleaned:
        text, findings = scrub(rec["text"])
        pii_counts.update(f.pii_type for f in findings)
        scrubbed.append({**rec, "text": text})

    deduped, dedup_stats = deduplicate(scrubbed, cfg)

    final: list[dict[str, Any]] = []
    for rec in deduped:
        _, residual = scrub(rec["text"])
        if residual and cfg["pii"]["fail_on_residual"]:
            raise RuntimeError("PII residuelle detectee apres nettoyage")
        final.append(
            {
                "id": hashlib.sha256(rec["text"].encode("utf-8")).hexdigest()[:16],
                "text": rec["text"],
                "lang": rec["lang"],
                "source_id": rec["source_id"],
                "spdx_license": by_id[rec["source_id"]]["spdx_license"],
            }
        )

    stats.update(
        dropped=dict(sorted(dropped.items())),
        pii_findings=dict(sorted(pii_counts.items())),
        after_clean=len(cleaned),
        output_rows=len(final),
        **dedup_stats,
    )
    hashes = {
        "input_sha256": sha256_file(in_path),
        "config_sha256": sha256_file(config_path),
        "sources_sha256": sha256_file(sources_md),
    }
    manifest = write_dataset(final, out_dir, cfg, by_id, stats, hashes)
    log.info("done", extra={"ctx": {"rows": len(final), "out": str(out_dir)}})
    return manifest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=ROOT / "configs" / "pipeline.yaml")
    ap.add_argument("--sample", action="store_true", help="utilise la fixture hors ligne")
    ap.add_argument("--input", type=Path, default=None, help="fichier JSONL {text, source_id}")
    ap.add_argument("--output", type=Path, default=None)
    args = ap.parse_args(argv)
    run(args.config, args.input, args.output, args.sample)
    return 0


if __name__ == "__main__":
    sys.exit(main())