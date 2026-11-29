"""Normalisation helpers for VAT candidates, company names and postcodes."""
from __future__ import annotations

import math
import re
from typing import Any

_VAT_SEPARATORS = re.compile(r"[\s.\-/]")


def clean_text(value: Any) -> str:
    """Turn any input cell into a safe string. Missing -> '' (never the text 'NAN').

    pandas represents empty CSV cells as float NaN even with dtype=str, and NaN is
    truthy in Python, so `if value:` does not catch it. This is the single place
    where missing values are recognised: None, float NaN/inf, numpy NaN, pandas
    NA/NaT, and empty or whitespace-only strings all become ''.
    Non-missing numbers are converted to text (123 / 123.0 -> '123').
    """
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, (int, float)) or type(value).__module__ == "numpy":
        try:
            f = float(value)
        except (TypeError, ValueError):
            return ""
        if math.isnan(f) or math.isinf(f):
            return ""
        return str(int(f)) if f.is_integer() else str(f)
    try:  # pandas.NA, pandas.NaT and similar sentinels
        import pandas as pd
        if pd.isna(value):
            return ""
    except (ImportError, TypeError, ValueError):
        pass
    return str(value).strip()


def compact_vat(raw: Any) -> str:
    """'GB 123 4567 89' -> '123456789'. Strips GB/XI prefix and separators.

    XI is the Northern Ireland prefix for the same UK VRN, so it is stripped too.
    Returns '' for empty input. Does NOT validate - see checksum.is_valid_vrn.
    """
    raw = clean_text(raw)
    if not raw:
        return ""
    s = _VAT_SEPARATORS.sub("", raw).upper()
    if s.startswith(("GB", "XI")):
        s = s[2:]
    return s


def vrn_core(compact: str) -> str:
    """The 9-digit VRN without a branch suffix (12 -> 9 digits)."""
    return compact[:9] if len(compact) == 12 and compact.isdigit() else compact


# Legal-form words removed before comparing names. Order matters (longest first).
_LEGAL_SUFFIXES = [
    "LIMITED LIABILITY PARTNERSHIP", "PUBLIC LIMITED COMPANY", "COMMUNITY INTEREST COMPANY",
    "LIMITED", "LTD", "PLC", "LLP", "CIC", "CYFYNGEDIG", "CYF", "COMPANY", "CO",
]
_SUFFIX_RE = re.compile(r"\b(" + "|".join(_LEGAL_SUFFIXES) + r")\b")
_NON_ALNUM = re.compile(r"[^A-Z0-9 ]+")
_SPACES = re.compile(r"\s+")


def normalise_name(name: Any) -> str:
    """'J. Smith Building Svcs Limited' -> 'J SMITH BUILDING SVCS'.

    Used for entity matching: the pipeline compares the HMRC-registered name with the
    Companies House name after removing punctuation, '&'/'AND' and legal suffixes.
    Abbreviations (SVCS vs SERVICES) are handled later by fuzzy similarity,
    not here.
    """
    name = clean_text(name)
    if not name:
        return ""
    s = name.upper().replace("&", " AND ")
    s = _NON_ALNUM.sub(" ", s)
    s = _SUFFIX_RE.sub(" ", s)
    s = re.sub(r"^THE\b", " ", s.strip())
    return _SPACES.sub(" ", s).strip()


def normalise_postcode(pc: Any) -> str:
    """' sw1a 1aa ' -> 'SW1A1AA' (no space) for exact comparison."""
    return re.sub(r"\s+", "", clean_text(pc)).upper()


def postcode_outward(pc: Any) -> str:
    """'SW1A 1AA' -> 'SW1A' (district). Inward code is always the last 3 chars."""
    p = normalise_postcode(pc)
    return p[:-3] if len(p) > 3 else p
