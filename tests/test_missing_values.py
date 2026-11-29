"""Regression tests for the Colab run 1 crash (2026-11-23):
AttributeError: 'float' object has no attribute 'upper', caused by NaN previous names.
"""
import io
import math

import numpy as np
import pandas as pd
import pytest

from vatdisc import discover_web as dw
from vatdisc.normalise import clean_text, compact_vat, normalise_name, normalise_postcode

MISSING = [None, float("nan"), np.nan, np.float64("nan"), pd.NA, pd.NaT, "", "   ", float("inf")]


@pytest.mark.parametrize("value", MISSING)
def test_clean_text_missing_becomes_empty(value):
    assert clean_text(value) == ""


@pytest.mark.parametrize("value,expected", [
    ("Acme Widgets Ltd", "Acme Widgets Ltd"), ("  padded  ", "padded"),
    (123, "123"), (123.0, "123"), (12.5, "12.5"), (np.int64(7), "7"),
])
def test_clean_text_real_values(value, expected):
    assert clean_text(value) == expected


@pytest.mark.parametrize("value", MISSING)
def test_normalisers_never_crash_or_emit_nan(value):
    for f in (normalise_name, normalise_postcode, compact_vat):
        out = f(value)
        assert out == "" and "NAN" not in out.upper()


def test_normalise_name_ordinary_names_unchanged():
    assert normalise_name("J. Smith Building Svcs Limited") == "J SMITH BUILDING SVCS"
    assert normalise_name("NA LTD") == "NA"            # a real name, not a missing value


def test_exact_failing_call_from_colab_traceback():
    # previous_names as built by run 1: a tuple containing NaN floats
    prev = (float("nan"),) * 10
    level, _ = dw.association_evidence("J Smith Building Services Ltd, Company No. 01234567",
                                       "01234567", "J SMITH BUILDING SERVICES LTD", "LS1 1AA", prev)
    assert level == "STRONG"


def test_previous_names_with_missing_entries_still_match_real_one():
    prev = (np.nan, None, "", "   ", "SMITH BUILDERS LIMITED", pd.NA)
    level, _ = dw.association_evidence("Smith Builders Ltd, Company No. 01234567",
                                       "01234567", "J SMITH BUILDING SERVICES LTD", "", prev)
    assert level == "STRONG"


def test_clean_company_row_drops_missing_previous_names():
    row = {"sample_id": "UK1", "company_number": "01234567", "company_name": "X LTD",
           "stratum": "S2_micro", "postcode": float("nan"),
           "previous_name_1": "OLD X LIMITED", "previous_name_2": float("nan"),
           "previous_name_3": None, "previous_name_4": ""}
    c = dw.clean_company_row(row)
    assert c["previous_names"] == ("OLD X LIMITED",) and c["postcode"] == ""


@pytest.mark.parametrize("field", ["sample_id", "company_number", "company_name"])
def test_missing_required_field_is_a_clear_error(field):
    row = {"sample_id": "UK1", "company_number": "01234567", "company_name": "X LTD",
           "stratum": "S2", "postcode": "LS1 1AA", field: float("nan")}
    with pytest.raises(ValueError, match=field):
        dw.clean_company_row(row)


def _rows_like_notebook02():
    """Rows built exactly as NB02 builds them: read_csv(dtype=str) -> to_dict('records')."""
    csv = ("sample_id,company_number,company_name,stratum,postcode,"
           + ",".join(f"previous_name_{i}" for i in range(1, 11)) + "\n"
           "UK0001,01234567,J SMITH BUILDING SERVICES LTD,S3_small,LS1 1AA" + "," * 10 + "\n")
    rows = pd.read_csv(io.StringIO(csv), dtype=str).to_dict("records")
    assert isinstance(rows[0]["previous_name_1"], float) and math.isnan(rows[0]["previous_name_1"])
    return rows


class _Fetcher:
    def __init__(self, pages, explode=()):
        self.pages, self.explode = pages, set(explode)

    def get(self, url):
        from bs4 import BeautifulSoup
        if any(d in url for d in self.explode):
            raise RuntimeError("simulated parser failure")
        p = dw.Page(url=url, final_url=url, fetched_at="t")
        html = self.pages.get(url)
        if html is None:
            p.error = "ConnectionError"
            return p
        p.status, p.ok, p.html, p.sha256 = 200, True, html, "h"
        p.text = BeautifulSoup(html, "html.parser").get_text(" ")
        return p


SITE = ("<html><body>J Smith Building Services Ltd. Company No. 01234567. "
        "VAT Reg No. GB 980 7806 84</body></html>")


def test_end_to_end_with_nan_rows_does_not_crash(monkeypatch):
    row = _rows_like_notebook02()[0]
    monkeypatch.setattr(dw, "resolves", lambda d: d == "jsmithbuildingservices.co.uk")
    r = dw.discover_company(row, _Fetcher({"https://jsmithbuildingservices.co.uk/": SITE}))
    assert r.n_errors == 0 and r.evidence == "STRONG"
    assert r.outcome == "VAT_CANDIDATE_ON_ASSOCIATED_SITE"


def test_exception_on_one_domain_is_recorded_not_lost(monkeypatch):
    row = _rows_like_notebook02()[0]
    monkeypatch.setattr(dw, "resolves", lambda d: d == "jsmithbuildingservices.co.uk")
    r = dw.discover_company(row, _Fetcher({}, explode=["jsmithbuildingservices.co.uk"]))
    assert r.outcome == "PIPELINE_ERROR"               # not disguised as "nothing found"
    assert r.n_errors == 1 and "RuntimeError" in r.error_detail
    assert r.domains_resolved == 1                     # partial work is preserved
    failed = [a for a in r.attempts if a["resolves"]]
    assert len(failed) == 1 and failed[0]["error"].startswith("EXCEPTION")
    assert len(r.attempts) == r.domains_generated      # every generated domain is accounted for


def test_exception_on_one_domain_does_not_block_the_next(monkeypatch):
    row = _rows_like_notebook02()[0]
    bad, good = "jsmithbuildingservices.co.uk", "jsmithbuildingservices.com"
    monkeypatch.setattr(dw, "resolves", lambda d: d in (bad, good))
    r = dw.discover_company(row, _Fetcher({f"https://{good}/": SITE}, explode=[bad]))
    assert r.outcome == "VAT_CANDIDATE_ON_ASSOCIATED_SITE" and r.best_domain == good
    assert r.n_errors == 1                              # the failure is still visible
