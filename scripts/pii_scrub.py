"""Detection et remplacement de PII par regex + validateurs (Luhn, mod97 IBAN, cle NIR).

Interface figee : scrub(text) -> (texte_nettoye, [Finding]).
Les positions des Finding se rapportent au texte d'entree.
"""

from __future__ import annotations

import ipaddress
import re
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    pii_type: str  # EMAIL | PHONE | IBAN | FR_NIR | IPV4 | IPV6 | CREDIT_CARD
    start: int
    end: int
    replacement: str


def luhn_ok(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if not 13 <= len(digits) <= 19:
        return False
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def iban_ok(value: str) -> bool:
    iban = value.replace(" ", "")
    if not 15 <= len(iban) <= 34:
        return False
    rearranged = iban[4:] + iban[:4]
    numeric = "".join(str(int(c, 36)) for c in rearranged)
    return int(numeric) % 97 == 1


def nir_ok(value: str) -> bool:
    compact = value.replace(" ", "")
    if len(compact) != 15:
        return False
    base = compact[:13].replace("2A", "19").replace("2B", "18")
    if not base.isdigit():
        return False
    return 97 - int(base) % 97 == int(compact[13:])


def ipv6_ok(value: str) -> bool:
    try:
        ipaddress.IPv6Address(value)
    except ValueError:
        return False
    return True


def _always(_: str) -> bool:
    return True


_IBAN_PATTERN = (
    r"(?<![A-Za-z0-9])[A-Z]{2}\d{2}"
    r"(?: ?[A-Z0-9]{4}){2,7}"
    r"(?: ?[A-Z0-9]{1,4})?(?![A-Za-z0-9])"
)
_IPV4_OCTET = r"(?:25[0-5]|2[0-4]\d|1?\d?\d)"
_IPV4_PATTERN = r"(?<![\d.])(?:" + _IPV4_OCTET + r"\.){3}" + _IPV4_OCTET + r"(?![\d.])"

# (type, regex, validateur) dans l'ordre de priorite ; les chevauchements sont ecartes.
_RULES: list[tuple[str, re.Pattern[str], Callable[[str], bool]]] = [
    ("EMAIL", re.compile(r"[\w.%+-]+@[\w-]+(?:\.[\w-]+)+"), _always),
    ("IBAN", re.compile(_IBAN_PATTERN), iban_ok),
    (
        "FR_NIR",
        re.compile(
            r"(?<!\d)[12] ?\d{2} ?(?:0[1-9]|1[0-2]) ?(?:\d{2}|2[AB]) ?\d{3} ?\d{3} ?\d{2}(?!\d)"
        ),
        nir_ok,
    ),
    ("CREDIT_CARD", re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)"), luhn_ok),
    (
        "IPV6",
        re.compile(r"(?<![\w:])(?:[0-9A-Fa-f]{0,4}:){2,7}[0-9A-Fa-f]{0,4}(?![\w:])"),
        ipv6_ok,
    ),
    ("IPV4", re.compile(_IPV4_PATTERN), _always),
    (
        "PHONE",
        re.compile(r"(?<![\w+])(?:(?:\+|00)33[\s.-]?|0)[1-9](?:[\s.-]?\d{2}){4}(?!\d)"),
        _always,
    ),
    (
        "PHONE",
        re.compile(r"(?<![\w+])\+\d{1,3}(?:[\s.-]?\d{2,4}){2,4}(?!\d)"),
        _always,
    ),
]


def scrub(text: str) -> tuple[str, list[Finding]]:
    accepted: list[Finding] = []
    for pii_type, pattern, validator in _RULES:
        for m in pattern.finditer(text):
            start, end = m.span()
            if not validator(m.group(0)):
                continue
            if any(start < f.end and f.start < end for f in accepted):
                continue
            accepted.append(Finding(pii_type, start, end, f"<{pii_type}>"))
    accepted.sort(key=lambda f: f.start)
    out: list[str] = []
    pos = 0
    for f in accepted:
        out.append(text[pos : f.start])
        out.append(f.replacement)
        pos = f.end
    out.append(text[pos:])
    return "".join(out), accepted