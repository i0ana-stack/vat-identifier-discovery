"""Company-number normalisation and comparison (vatdisc 0.1.3, D-023).

Regression for pilot run 3 (run_20261123T174111Z): MR FUDGESTO LTD, NI702760. The site's
number was zero-padded into "00702760" (an England & Wales format), treated as a different
company, and the evidence dropped to WEAK.
"""
import pytest
from vatdisc import discover_web as dw

NI_NAME, NI_NO, NI_PC = "MR FUDGESTO LTD", "NI702760", "BT1 1AA"
BASE = "Mr Fudgesto Ltd, 1 High Street, Belfast BT1 1AA. "


def ev(text, number=NI_NO, name=NI_NAME, pc=NI_PC):
    return dw.association_evidence(text, number, name, pc)


# ---- Northern Ireland: the pilot case ---------------------------------------------------
@pytest.mark.parametrize("printed", [
    "Company number NI702760", "Company number NI 702760", "Company No. NI-702760",
    "Company registration N.I. 702760", "Registered company NI: 702760", "company no ni702760"])
def test_ni_number_printed_with_prefix_is_exact(printed):
    level, sig = ev(BASE + printed)
    assert level == "STRONG" and sig["number"] and sig["number_match"] == "EXACT"
    assert sig["other_company_numbers"] == ""


def test_ni_bare_digits_with_jurisdiction_is_inferred_and_capped_at_medium():
    # D-025: six digits + "Northern Ireland" is an inference, not the printed identifier
    level, sig = ev(BASE + "Registered in Northern Ireland. Company No: 702760")
    assert level == "MEDIUM" and sig["number"] is False
    assert sig["number_match"] == "INFERRED_JURISDICTION_CONTEXT"
    assert sig["other_company_numbers"] == ""          # no invented 00702760 conflict


def test_inferred_match_lifts_name_only_to_medium_never_strong():
    text = "Mr Fudgesto Ltd. Registered in Northern Ireland, company number 702760"   # no postcode
    level, sig = ev(text, pc="")
    assert level == "MEDIUM" and sig["number_match"] == "INFERRED_JURISDICTION_CONTEXT"


def test_inferred_match_without_name_is_weak():
    level, sig = ev("Another trading name. Registered in Northern Ireland, company number 702760", pc="")
    assert level == "WEAK" and sig["number"] is False


def test_ni_bare_digits_without_jurisdiction_is_compatible_not_evidence():
    level, sig = ev(BASE + "Company No: 702760")
    assert sig["number"] is False and sig["number_match"] == "PREFIX_OMITTED_UNCONFIRMED"
    assert sig["other_company_numbers"] == "" and level == "MEDIUM"   # name + postcode only


def test_ni_bare_digits_with_wrong_jurisdiction_is_not_confirmed():
    level, sig = ev(BASE + "Registered in England and Wales. Company No: 702760")
    assert sig["number_match"] == "PREFIX_OMITTED_UNCONFIRMED" and level == "MEDIUM"


def test_zero_padded_digits_are_not_treated_as_a_different_company():
    # A site printing "00702760" for an NI company: same significant digits -> not a conflict
    level, sig = ev(BASE + "Registered in Northern Ireland, company number 00702760")
    assert sig["other_company_numbers"] == "" and level == "MEDIUM"      # inferred, not STRONG
    assert sig["number_match"] == "INFERRED_JURISDICTION_CONTEXT"


# ---- genuinely different numbers stay conflicts --------------------------------------------
@pytest.mark.parametrize("printed,shown", [
    ("Company number NI702761", "NI702761"),            # different NI company
    ("Registered in Northern Ireland. Company No: 702761", "702761"),
    ("Company number SC702760", "SC702760"),            # same digits, different register
])
def test_different_numbers_remain_conflicts(printed, shown):
    level, sig = ev(BASE + printed)
    assert sig["other_company_numbers"] == shown and sig["number"] is False and level == "WEAK"


def test_ni_number_on_page_conflicts_with_ew_target_of_same_digits():
    # Target is the England & Wales company 00702760; the page states NI702760 -> different company
    level, sig = ev("Some Firm Ltd, Company number NI702760", number="00702760", name="SOME FIRM LTD", pc="")
    assert sig["other_company_numbers"] == "NI702760" and level == "WEAK"


# ---- Scotland and other prefixes --------------------------------------------------------
def test_scottish_bare_digits_inferred_by_scotland_is_medium():
    level, sig = ev("Acme Ltd. Registered in Scotland No. 123456", number="SC123456", name="ACME LTD", pc="")
    assert level == "MEDIUM" and sig["number_match"] == "INFERRED_JURISDICTION_CONTEXT"


def test_scottish_number_printed_with_prefix_is_strong():
    level, sig = ev("Acme Ltd. Registered in Scotland No. SC 123456", number="SC123456", name="ACME LTD", pc="")
    assert level == "STRONG" and sig["number_match"] == "EXACT"


def test_scottish_bare_digits_not_confirmed_by_northern_ireland():
    level, sig = ev("Acme Ltd. Registered in Northern Ireland No. 123456", number="SC123456",
                    name="ACME LTD", pc="")
    assert sig["number_match"] == "PREFIX_OMITTED_UNCONFIRMED" and level == "WEAK"   # name only


def test_llp_bare_digits_can_never_be_confirmed():
    # OC (E&W LLP) digits printed alone are indistinguishable from the 8-digit company 00461498
    level, sig = ev("Acme LLP. Registered in England and Wales No. 461498", number="OC461498",
                    name="ACME LLP", pc="")
    assert sig["number_match"] == "PREFIX_OMITTED_UNCONFIRMED" and sig["number"] is False


# ---- ordinary England & Wales numbers (unchanged behaviour) -------------------------------
@pytest.mark.parametrize("printed", ["Company No. 01234567", "Company No. 1234567", "Reg. no 01234567"])
def test_ew_number_with_or_without_leading_zero_is_exact(printed):
    level, sig = ev("J Smith Building Services Ltd. " + printed, number="01234567",
                    name="J SMITH BUILDING SERVICES LTD", pc="")
    assert level == "STRONG" and sig["number"] and sig["other_company_numbers"] == ""


def test_ew_different_number_is_conflict():
    level, sig = ev("J Smith Building Services Ltd. Company No. 07654321", number="01234567",
                    name="J SMITH BUILDING SERVICES LTD", pc="")
    assert sig["other_company_numbers"] == "07654321" and level == "WEAK"


def test_split_company_number():
    assert dw.split_company_number("NI702760") == ("NI", "702760")
    assert dw.split_company_number("R0000123") == ("R0", "000123")
    assert dw.split_company_number("01234567") == ("", "01234567")


def test_raw_numbers_are_recorded_for_audit():
    _, sig = ev(BASE + "Company No. NI-702760")
    assert "NI-702760" in sig["company_numbers_seen"]


def test_vat_context_is_still_excluded():
    assert dw.company_numbers_on_page("VAT Registration No: 702760") == []
