from typing import Any

from scripts.clean import clean_records, detect_language, normalize_text
from scripts.dedup import deduplicate


def test_normalize_nfc_and_controls() -> None:
    decomposed = "e\u0301te\u200b  \x00ok"
    assert normalize_text(decomposed) == "été ok"


def test_detect_language() -> None:
    assert detect_language("The quick brown fox jumps over the lazy dog near the river.") == "en"
    assert detect_language("12345 !!!") == "unknown"


def test_clean_filters(cfg: dict[str, Any]) -> None:
    recs = [
        {"text": "court"},
        {"text": "Die Geschichte der Astronomie beginnt mit frühen Kulturen und ihren Kalendern, "
         "die den Himmel sorgfältig beobachteten und die Landwirtschaft leiteten."},
        {"text": "The history of astronomy begins with early civilizations that observed the sky "
         "with great care and built calendars to guide agriculture."},
    ]
    kept, dropped = clean_records(recs, cfg)
    assert len(kept) == 1
    assert dropped["too_short"] == 1 and dropped["language_not_allowed"] == 1


def test_dedup_exact_and_near(cfg: dict[str, Any]) -> None:
    base = ("The history of astronomy begins with early civilizations that carefully observed the "
            "motion of the sun, the moon and the planets across the sky over many centuries.")
    other = ("Les réseaux de neurones apprennent des représentations utiles à partir de grandes "
             "collections de textes, ce qui permet de résoudre de nombreuses tâches.")
    recs = [{"text": base}, {"text": base.upper()}, {"text": base + " Thank you."}, {"text": other}]
    kept, stats = deduplicate(recs, cfg)
    assert stats == {"exact_duplicates": 1, "near_duplicates": 1}
    assert len(kept) == 2