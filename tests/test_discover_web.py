"""Offline tests for the discovery logic, using fixed HTML strings (no network)."""
import pytest
from vatdisc import discover_web as dw

FOOTER = ("<html><body><a href='/contact-us'>Contact</a><a href='https://other.com/terms'>x</a>"
          "<a href='/privacy-policy'>Privacy</a><footer>J Smith Building Services Ltd. "
          "Registered in England and Wales, Company No. 01234567. Registered office: "
          "1 High St, Leeds LS1 1AA. VAT Reg No. GB 980 7806 84. Tel 0113 496 0000, "
          "info@jsmith.example</footer></body></html>")


def test_domain_candidates_cover_obvious_guesses():
    d = dw.domain_candidates("J SMITH BUILDING SERVICES LTD")
    assert "jsmithbuildingservices.co.uk" in d
    assert "j-smith-building-services.com" in d
    assert "jsmithbuildingservicesltd.co.uk" in d
    assert "jsmithbuilding.co.uk" in d          # generic word 'SERVICES' dropped


def test_extract_vat_from_footer_text():
    text = dw.re.sub(r"<[^>]+>", " ", FOOTER)
    c = dw.extract_vat_candidates(text)
    assert len(c) == 1 and c[0].vrn == "980780684" and c[0].checksum_valid
    assert "[phone]" in c[0].context and "[email]" in c[0].context   # redaction


@pytest.mark.parametrize("snippet,expected", [
    ("VAT number: 980780684", "980780684"),
    ("VAT No GB980780684", "980780684"),
    ("V.A.T. reg GB 980 7806 84", "980780684"),          # caught by GB-prefix rule
    ("VAT Registration Number 980 7806 84 001", "980780684"),
    ("Our VAT: GB-980-7806-84", "980780684"),
])
def test_vat_formats(snippet, expected):
    assert [c.vrn for c in dw.extract_vat_candidates(snippet)] == [expected]


def test_phone_numbers_are_not_candidates():
    assert dw.extract_vat_candidates("Call 01134960000 or +44 113 496 0000. Prices exclude VAT.") == []


def test_invalid_checksum_is_flagged_not_dropped():
    c = dw.extract_vat_candidates("VAT No: 123456789")
    assert len(c) == 1 and not c[0].checksum_valid


NAME = "J SMITH BUILDING SERVICES LTD"


def _ev(text, number="01234567", name=NAME, pc="LS1 1AA", prev=()):
    return dw.association_evidence(text, number, name, pc, prev)[0]


def test_association_levels():
    text = dw.re.sub(r"<[^>]+>", " ", FOOTER)
    assert _ev(text) == "STRONG"                                       # number + name
    assert _ev("J Smith Building Services, LS1 1AA", number="09999999") == "MEDIUM"  # name + postcode
    assert _ev("J Smith Building Services", number="09999999") == "WEAK"
    assert _ev("Something else", number="09999999") == "NONE"


def test_number_alone_is_never_strong():
    # A look-alike or copied page that shows the target company number but not the target name.
    assert _ev("Acme Widgets plc. Company No. 01234567") == "MEDIUM"
    assert _ev("Company number 1234567", name="X LTD", pc="") == "MEDIUM"   # leading zero dropped


def test_different_company_number_downgrades():
    # Same trading name, but the site states it is a DIFFERENT registered company.
    assert _ev("J Smith Building Services Ltd, Company No. 07654321, LS1 1AA") == "WEAK"
    assert _ev("Other Firm Ltd, Registered in England No. 07654321") == "NONE"


def test_group_site_with_several_numbers_is_capped_at_medium():
    t = ("J Smith Building Services Ltd (Company No. 01234567) and "
         "J Smith Holdings Ltd (Company No. 07654321) are members of the J Smith group.")
    level, sig = dw.association_evidence(t, "01234567", NAME, "LS1 1AA")
    assert level == "MEDIUM" and sig["other_company_numbers"] == "07654321"


def test_previous_name_counts_as_name():
    t = "Smith Builders Ltd, Company No. 01234567"
    assert _ev(t, prev=("SMITH BUILDERS LIMITED",)) == "STRONG"


def test_vat_registration_number_is_not_read_as_company_number():
    assert dw.registration_numbers_on_page("VAT Registration No: 12345678") == set()
    assert dw.registration_numbers_on_page("Registered in Scotland No. SC123456") == {"SC123456"}
    # D-023: digits-only numbers are reported as printed, never zero-padded
    assert dw.registration_numbers_on_page("Company Reg No 1234567") == {"1234567"}


def test_stripped_number_needs_keyword():
    assert _ev("ref 1234567 order", name="X LTD", pc="") == "NONE"


def test_legal_links_same_host_only():
    links = dw.legal_links(FOOTER, "https://jsmith.example/")
    assert links == ["https://jsmith.example/contact-us", "https://jsmith.example/privacy-policy"]


def test_parked_detection():
    assert dw.PARKED_RE.search("This domain is for sale! Buy this domain today")


def test_outcome_and_tier():
    r = dw.CompanyResult("UK0001", "01234567", "X LTD", "S3_small", domains_resolved=1,
                         pages_fetched=2, evidence="STRONG")
    r.candidates = [dict(domain_evidence="STRONG", checksum_valid=True)]
    assert dw.classify_outcome(r) == "VAT_CANDIDATE_ON_ASSOCIATED_SITE"
    assert dw.verification_tier(r.candidates[0]).startswith("T1")
    r2 = dw.CompanyResult("UK0002", "02", "Y LTD", "S1_no_accounts_yet")
    assert dw.classify_outcome(r2) == "NO_DOMAIN_RESOLVED"


def test_vat_followed_by_phone_digits_is_truncated_to_nine():
    c = dw.extract_vat_candidates("VAT 980 7806 84 0113 496 0000")
    assert [x.vrn for x in c] == ["980780684"] and c[0].method.endswith("_truncated")


class _FakeFetcher:
    """Serves fixed pages instead of the internet."""
    def __init__(self, pages):
        self.pages, self.calls = pages, []

    def get(self, url):
        from bs4 import BeautifulSoup
        self.calls.append(url)
        html = self.pages.get(url)
        p = dw.Page(url=url, final_url=url, fetched_at="2026-11-20T00:00:00+00:00")
        if html is None:
            p.error = "ConnectionError"
            return p
        p.status, p.ok, p.html, p.sha256 = 200, True, html, "x"
        p.text = dw.re.sub(r"\s+", " ", BeautifulSoup(html, "html.parser").get_text(" "))
        return p


def test_discover_company_end_to_end_offline(monkeypatch):
    # .co.uk is tried before .com, so the look-alike is fetched first and the real
    # site second; the pipeline stops once association evidence is STRONG.
    lookalike = "jsmithbuildingservices.co.uk"         # resolves, but belongs to someone else
    good = "jsmithbuildingservices.com"
    monkeypatch.setattr(dw, "resolves", lambda d: d in (good, lookalike))
    pages = {
        f"https://{lookalike}/": "<html><body>J Smith Building Services Inc, Ohio. "
                                 "VAT No GB 999 9999 73</body></html>",
        f"https://{good}/": FOOTER.replace("/contact-us", f"https://{good}/contact-us"),
        f"https://{good}/contact-us": "<html><body>Contact us</body></html>",
        f"https://{good}/privacy-policy": "<html><body>Privacy</body></html>",
    }
    f = _FakeFetcher(pages)
    row = dict(sample_id="UK9999", company_number="01234567",
               company_name="J SMITH BUILDING SERVICES LTD", stratum="S3_small", postcode="LS1 1AA")
    r = dw.discover_company(row, f)
    assert r.best_domain == good and r.evidence == "STRONG"
    assert r.outcome == "VAT_CANDIDATE_ON_ASSOCIATED_SITE"
    by_domain = {c["domain"]: c for c in r.candidates}
    assert by_domain[good]["vrn"] == "980780684"
    # the look-alike site's number is kept, but tagged with WEAK evidence -> lower tier
    assert by_domain[lookalike]["domain_evidence"] == "WEAK"
    assert dw.verification_tier(by_domain[lookalike]).startswith("T3")


def test_no_domain_resolves(monkeypatch):
    monkeypatch.setattr(dw, "resolves", lambda d: False)
    r = dw.discover_company(dict(sample_id="UK1", company_number="17524390",
                                 company_name="IANCU88 LTD", stratum="S1", postcode=""), _FakeFetcher({}))
    assert r.outcome == "NO_DOMAIN_RESOLVED" and r.domains_resolved == 0
    assert len(r.attempts) == r.domains_generated > 0


def test_lookalike_showing_our_number_does_not_stop_the_search(monkeypatch):
    """A look-alike that displays the target company number (copied) but another name is only
    MEDIUM, so the pipeline keeps going and finds the STRONG real site."""
    lookalike, good = "jsmithbuildingservices.co.uk", "jsmithbuildingservices.com"
    monkeypatch.setattr(dw, "resolves", lambda d: d in (lookalike, good))
    pages = {
        f"https://{lookalike}/": "<html><body>Best Builders Ltd. Company No. 01234567. "
                                 "VAT No GB 999 9999 73</body></html>",
        f"https://{good}/": FOOTER,
    }
    row = dict(sample_id="UK9998", company_number="01234567", company_name=NAME,
               stratum="S3_small", postcode="LS1 1AA")
    r = dw.discover_company(row, _FakeFetcher(pages))
    ev = {a["domain"]: a["evidence"] for a in r.attempts if a["resolves"]}
    assert ev == {lookalike: "MEDIUM", good: "STRONG"}
    assert r.best_domain == good
