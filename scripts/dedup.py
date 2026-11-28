"""Deduplication exacte (SHA-256) et quasi-deduplication (MinHash LSH, seed fixe)."""

from __future__ import annotations

import hashlib
from typing import Any

from datasketch import MinHash, MinHashLSH


def canonical(text: str) -> str:
    return " ".join(text.casefold().split())


def shingles(text: str, k: int) -> set[str]:
    words = canonical(text).split()
    if len(words) <= k:
        return {" ".join(words)}
    return {" ".join(words[i : i + k]) for i in range(len(words) - k + 1)}


def make_minhash(text: str, num_perm: int, seed: int, k: int) -> MinHash:
    mh = MinHash(num_perm=num_perm, seed=seed)
    for sh in sorted(shingles(text, k)):
        mh.update(sh.encode("utf-8"))
    return mh


def deduplicate(
    records: list[dict[str, Any]], cfg: dict[str, Any]
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    dcfg = cfg["dedup"]
    lsh = MinHashLSH(threshold=dcfg["threshold"], num_perm=dcfg["num_perm"])
    seen: set[str] = set()
    kept: list[dict[str, Any]] = []
    exact = near = 0
    for rec in records:
        digest = hashlib.sha256(canonical(rec["text"]).encode("utf-8")).hexdigest()
        if digest in seen:
            exact += 1
            continue
        mh = make_minhash(rec["text"], dcfg["num_perm"], dcfg["seed"], dcfg["shingle_words"])
        if lsh.query(mh):
            near += 1
            continue
        seen.add(digest)
        lsh.insert(str(len(kept)), mh)
        kept.append(rec)
    return kept, {"exact_duplicates": exact, "near_duplicates": near}