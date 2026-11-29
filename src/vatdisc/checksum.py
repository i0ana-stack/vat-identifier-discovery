"""UK VAT registration number (VRN) format and checksum rules.

A check digit pair catches typos and random digit strings (phone numbers,
invoice numbers). It is a FILTER, not verification: a number can pass the
checksum and still not be registered, or belong to a different company.

Rules (as implemented in the open-source python-stdnum library, `stdnum.gb.vat`,
which the tests cross-check against):
  * 9 digits:  weighted sum of digits with weights 8,7,6,5,4,3,2 for d1..d7,
               plus the last two digits read as a number (weights 10,1).
               total % 97 must be 0  (original "mod 97" series), or, for numbers
               whose first three digits are >= 100, 42 or 55 (the newer "9755"
               series, where 55 is added before taking mod 97).
  * 12 digits: a 9-digit VRN + 3-digit branch identifier; checksum on first 9.
  * GDnnn (government departments, nnn < 500) and HAnnn (health authorities,
    nnn >= 500): no checksum.
Random 9-digit strings pass with probability ~2-3/97, i.e. roughly 2-3%.
"""
from __future__ import annotations

WEIGHTS = (8, 7, 6, 5, 4, 3, 2, 10, 1)


def mod97_residue(nine_digits: str) -> int:
    return sum(w * int(d) for w, d in zip(WEIGHTS, nine_digits)) % 97


def is_valid_vrn(compact: str) -> bool:
    """`compact` must already be normalised (see normalise.compact_vat)."""
    if not compact:
        return False
    if len(compact) == 5 and compact[2:].isdigit():
        n = int(compact[2:])
        return (compact.startswith("GD") and n < 500) or (compact.startswith("HA") and n >= 500)
    if len(compact) in (9, 12) and compact.isdigit():
        r = mod97_residue(compact[:9])
        if int(compact[:3]) >= 100:
            return r in (0, 42, 55)
        return r == 0
    return False


def check_digits(first_seven: str, scheme: str = "mod97") -> str:
    """Compute the two check digits for 7 leading digits (used in tests/debate topic)."""
    s = sum(w * int(d) for w, d in zip(WEIGHTS[:7], first_seven))
    target = 0 if scheme == "mod97" else 42
    return f"{(target - s) % 97:02d}"
