"""Output tables keep their headers when empty (vatdisc 0.1.3, D-024).

Regression for pilot run 3 (run_20261123T174111Z): zero candidates produced a 1-byte
vat_candidates.csv that pandas.read_csv cannot read (EmptyDataError).
"""
import pandas as pd
from vatdisc import discover_web as dw


def _result(with_candidate=False):
    r = dw.CompanyResult("UK0001", "01234567", "X LTD", "S3_small", outcome="NO_DOMAIN_RESOLVED")
    r.attempts = [dict(sample_id="UK0001", domain="xltd.co.uk", source="name_guess", resolves=False,
                       homepage_status=None, final_url="", error="", parked=False, evidence="NONE",
                       pages=0, n_candidates=0)]
    if with_candidate:
        r.candidates = [dict(sample_id="UK0001", company_number="01234567", domain="xltd.co.uk",
                             domain_source="name_guess", domain_evidence="STRONG", url="https://xltd.co.uk/",
                             fetched_at="t", page_sha256="h", raw="GB 980 7806 84", vrn="980780684",
                             branch="", checksum_valid=True, method="vat_keyword", context="...")]
    return r


def test_zero_candidates_csv_is_readable_with_headers(tmp_path):
    p = tmp_path / "vat_candidates.csv"
    dw.candidates_frame([_result()]).to_csv(p, index=False)
    assert p.stat().st_size > 1
    back = pd.read_csv(p)                                    # must not raise EmptyDataError
    assert len(back) == 0 and list(back.columns) == dw.CANDIDATE_COLUMNS


def test_old_behaviour_was_unreadable(tmp_path):
    # Documents the defect: a column-less empty DataFrame writes a header-less file.
    p = tmp_path / "old.csv"
    pd.DataFrame([]).to_csv(p, index=False)
    try:
        pd.read_csv(p); raised = False
    except pd.errors.EmptyDataError:
        raised = True
    assert raised


def test_candidates_frame_adds_id_and_tier():
    df = dw.candidates_frame([_result(with_candidate=True)])
    assert list(df.columns[:len(dw.CANDIDATE_COLUMNS)]) == dw.CANDIDATE_COLUMNS
    assert df.loc[0, "candidate_id"] == "C0001" and df.loc[0, "verification_tier"].startswith("T1")


def test_attempts_frame_has_all_columns_even_for_unresolved_rows(tmp_path):
    df = dw.attempts_frame([_result()])
    assert list(df.columns[:len(dw.ATTEMPT_COLUMNS)]) == dw.ATTEMPT_COLUMNS
    p = tmp_path / "a.csv"; df.to_csv(p, index=False)
    assert list(pd.read_csv(p).columns[:len(dw.ATTEMPT_COLUMNS)]) == dw.ATTEMPT_COLUMNS


def test_empty_attempts_csv_is_readable(tmp_path):
    p = tmp_path / "a.csv"
    dw.attempts_frame([]).to_csv(p, index=False)
    assert list(pd.read_csv(p).columns) == dw.ATTEMPT_COLUMNS


def test_unknown_extra_fields_are_kept_not_dropped():
    r = _result(); r.attempts[0]["future_field"] = 1
    assert "future_field" in dw.attempts_frame([r]).columns
