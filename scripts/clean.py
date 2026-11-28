"""Normalisation NFC, filtre de longueur et filtre de langue."""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from typing import Any

from langdetect import DetectorFactory, detect
from langdetect.lang_detect_exception import LangDetectException


def normalize_text(text: str) -> str:
    t = unicodedata.normalize("NFC", text)
    # Retire les caracteres de controle et de format (dont zero-width) sauf \n et \t.
    t = "".join(c for c in t if c in "\n\t" or not unicodedata.category(c).startswith("C"))
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def detect_language(text: str, seed: int = 0) -> str:
    DetectorFactory.seed = seed
    try:
        return str(detect(text))
    except LangDetectException:
        return "unknown"


def clean_records(
    records: list[dict[str, Any]], cfg: dict[str, Any]
) -> tuple[list[dict[str, Any]], Counter[str]]:
    ccfg = cfg["clean"]
    dropped: Counter[str] = Counter()
    kept: list[dict[str, Any]] = []
    for rec in records:
        text = normalize_text(str(rec.get("text", "")))
        if len(text) < ccfg["min_chars"]:
            dropped["too_short"] += 1
            continue
        lang = detect_language(text, ccfg["langdetect_seed"])
        if lang not in ccfg["allowed_languages"]:
            dropped["language_not_allowed"] += 1
            continue
        kept.append({**rec, "text": text, "lang": lang})
    return kept, dropped