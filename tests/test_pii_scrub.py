import pytest

from scripts.pii_scrub import iban_ok, luhn_ok, nir_ok, scrub


def _nir_with_key(base13: str) -> str:
    n = int(base13.replace("2A", "19").replace("2B", "18"))
    return f"{base13}{97 - n % 97:02d}"


POSITIVES = [
    ("mail: jean.dupont@example.org fin", "EMAIL"),
    ("mail: élodie.martin@exemple.fr fin", "EMAIL"),
    ("tel 06 12 34 56 78 ok", "PHONE"),
    ("tel +33 6 12 34 56 78 ok", "PHONE"),
    ("tel 0033612345678 ok", "PHONE"),
    ("call +1 415 555 2671 now", "PHONE"),
    ("iban FR14 2004 1010 0505 0001 3M02 606 fin", "IBAN"),
    ("iban FR1420041010050500013M02606 fin", "IBAN"),
    ("carte 4111 1111 1111 1111 fin", "CREDIT_CARD"),
    ("carte 4111-1111-1111-1111 fin", "CREDIT_CARD"),
    ("ip 192.168.10.25 fin", "IPV4"),
    ("ip 2001:0db8:85a3:0000:0000:8a2e:0370:7334 fin", "IPV6"),
    ("ip 2001:db8::1 fin", "IPV6"),
    (f"nir {_nir_with_key('1850578006084')} fin", "FR_NIR"),
    (f"nir {_nir_with_key('185052A006084')} fin", "FR_NIR"),
]

NEGATIVES = [
    "date 2026-11-28 heure 12:30:45",
    "carte 4111 1111 1111 1112",  # Luhn invalide
    "iban FR00 2004 1010 0505 0001 3M02 606",  # mod97 invalide
    "version 1.2.3 et 999.999.999.999",
    "commande 12345678",
    "mail incomplet jean@ et @example",
]


@pytest.mark.parametrize(("text", "kind"), POSITIVES)
def test_positive(text: str, kind: str) -> None:
    out, findings = scrub(text)
    assert [f.pii_type for f in findings] == [kind]
    assert f"<{kind}>" in out
    f = findings[0]
    assert text[f.start : f.end] not in out


@pytest.mark.parametrize("text", NEGATIVES)
def test_negative(text: str) -> None:
    out, findings = scrub(text)
    assert findings == []
    assert out == text


def test_idempotent_and_multiple() -> None:
    text = "a@b.fr et c@d.fr, ip 10.0.0.1"
    out, findings = scrub(text)
    assert len(findings) == 3
    assert scrub(out) == (out, [])


def test_validators() -> None:
    assert luhn_ok("4111111111111111") and not luhn_ok("1234")
    assert iban_ok("FR1420041010050500013M02606") and not iban_ok("FR00")
    assert not nir_ok("123") and not nir_ok("1850578006084XX")