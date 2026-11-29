"""£0 website discovery and VAT-candidate extraction (route R1).

No search engine is queried. For each company:
  1. Candidate domains come from Wikidata (official website, P856, linked via the
     Companies House ID, P2622) and from name-based guesses (slug x {.co.uk,.com,.uk}).
  2. DNS resolution (free) filters out names that do not exist.
  3. The homepage plus up to MAX_LEGAL_PAGES "legal/contact/about" pages are fetched
     politely: identified User-Agent, robots.txt per RFC 9309 (see ROBOTS_POLICY),
     every redirect target checked, timeouts, size cap, per-host delay.
  4. COMPANY-DOMAIN ASSOCIATION EVIDENCE (not proof of ownership or domain control).
     UK companies must show their registered number and name on their websites
     (SI 2015/17 regs 24-25), so these identifiers on a site are good evidence that
     the site is *associated with* the company. Anyone can copy a number onto a page,
     so the number alone is never enough for STRONG:
       STRONG = CH number + registered (or previous) name, and no conflicting
                company number on the site
       MEDIUM = CH number without the name, OR name + registered postcode
       WEAK   = name only, or any match on a site that states a DIFFERENT company number
       NONE   = nothing
     All candidate domains come from the company's name or its Wikidata official
     website, so the domain itself is also name-related by construction.
  5. VAT candidates are extracted near the keyword "VAT" or after a GB/XI prefix,
     normalised and checksum-tested. Nothing here is "verified": that is HMRC's job.

Every attempt is logged, including the empty ones, so that "not found" always has a reason.
"""
from __future__ import annotations

import hashlib
import logging
import re
import socket
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

from .checksum import is_valid_vrn
from .normalise import clean_text, compact_vat, normalise_name, normalise_postcode, vrn_core

log = logging.getLogger(__name__)

USER_AGENT = ("vatdisc-research/0.1 (educational proof of concept; low volume; "
              "respects robots.txt)")
TLDS = ("co.uk", "com", "uk")
MAX_DOMAINS_TO_FETCH = 6
MAX_LEGAL_PAGES = 5
MAX_BYTES = 2_000_000
TIMEOUT = 10

GENERIC_WORDS = {"UK", "GROUP", "HOLDINGS", "SERVICES", "SOLUTIONS", "INTERNATIONAL",
                 "TRADING", "ENTERPRISES", "CONSULTING", "CONSULTANCY", "PROPERTIES",
                 "PROPERTY", "MANAGEMENT", "GLOBAL", "VENTURES", "INVESTMENTS", "AND"}
LEGAL_LINK_RE = re.compile(r"contact|about|terms|privacy|legal|imprint|impressum|"
                           r"company-?info|policies|policy|conditions|cookie", re.I)
PARKED_RE = re.compile(r"domain (?:is|may be) for sale|buy this domain|this domain is parked|"
                       r"parked free|domain parking|sedoparking|hugedomains", re.I)

# VAT patterns. (A) keyword-anchored, (B) GB/XI prefix anywhere.
_NUM = r"(?:GB|XI)?[\s.\-]?\d[\d\s.\-]{7,16}\d"
VAT_KEYWORD_RE = re.compile(
    r"\bVAT\b[\s:.\-#]{0,3}(?:reg(?:istration|istered|\.)?[\s.]*)?"
    r"(?:no\.?|number|num\.?|#|id\.?)?[\s:.\-#]{0,4}(" + _NUM + r")", re.I)
GB_PREFIX_RE = re.compile(r"\b((?:GB|XI)[\s.\-]?\d{3}[\s.\-]?\d{3,4}[\s.\-]?\d{2,3}(?:[\s.\-]?\d{3})?)\b")
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"(?:\+44\s?|\b0)(?:\d[\s-]?){9,10}\b")


# ----------------------------------------------------------------------------- domains
def _slug_variants(company_name: str) -> list[str]:
    tokens = [t for t in normalise_name(company_name).split() if t]
    if not tokens:
        return []
    variants = ["".join(tokens), "-".join(tokens), "".join(tokens) + "ltd"]
    core = [t for t in tokens if t not in GENERIC_WORDS]
    if core and core != tokens:
        variants.append("".join(core))
    no_and = [t for t in tokens if t != "AND"]
    if no_and != tokens:
        variants.append("".join(no_and))
    out = []
    for v in variants:
        v = v.lower()
        if 4 <= len(v) <= 63 and v not in out:
            out.append(v)
    return out


def domain_candidates(company_name: str) -> list[str]:
    return [f"{s}.{tld}" for s in _slug_variants(company_name) for tld in TLDS]


def resolves(domain: str) -> bool:
    try:
        socket.getaddrinfo(domain, 443)
        return True
    except (socket.gaierror, UnicodeError, OSError):
        return False


# ----------------------------------------------------------------------------- evidence
# ----------------------------------------------------------------------------- company numbers
# Companies House numbers are 8 characters: 8 digits (England & Wales companies) or a
# 2-character prefix + 6 digits (e.g. NI = Northern Ireland company, R0 = NI pre-partition,
# SC = Scottish company, OC/SO/NC = LLPs, LP/SL/NL = limited partnerships, FC = overseas).
# Prefix meanings: Companies House "Uniform Resource Identifiers (URI) Customer Guide" v1.1
# (05/12), prefix table p.7, upper-case rule p.3. 8-character format: HMRC GOV.UK service
# text ("8 numbers or 2 letters and 6 numbers") and the 2026-11-01 snapshot, where all
# 5,711,779 numbers have 8 characters (D-023, D-025).
#
# Normalisation rule (D-023):
#  * A number printed WITH its prefix ("NI702760", "NI 702760", "NI-702760", "N.I. 702760",
#    "NI: 702760") -> canonical prefix + 6 digits, compared exactly.
#  * A number printed as DIGITS ONLY is never zero-padded into an England & Wales number
#    when the target has a prefix (that would invent a different register entry, e.g.
#    00702760 for NI702760). It is compared on its significant digits:
#      - target is 8 digits (E&W): equal significant digits -> EXACT (E&W numbers are often
#        printed without leading zeros);
#      - target has a prefix: equal significant digits WITHOUT the printed prefix are never a
#        number match (D-025). If the page states the target's jurisdiction near the number
#        ("Northern Ireland" for NI/NC/NL/R0, "Scotland" for SC/SO/SL) the result is
#        INFERRED_JURISDICTION_CONTEXT: it can lift a name match to MEDIUM, never to STRONG.
#        Without that statement it is PREFIX_OMITTED_UNCONFIRMED: no evidence, no conflict;
#      - different significant digits -> CONFLICT.
#  * A number printed with a DIFFERENT prefix or different digits -> CONFLICT.
CH_PREFIXES = ("SC", "SO", "SL", "NI", "NC", "NL", "OC", "LP", "FC", "R0")
JURISDICTION_BY_PREFIX = {p: "northern ireland" for p in ("NI", "NC", "NL", "R0")}
JURISDICTION_BY_PREFIX.update({p: "scotland" for p in ("SC", "SO", "SL")})
JURISDICTION_WINDOW = 150     # characters either side of the number
_SEP = r"[\s.:\-]{0,3}"
_PREFIX_RE = r"(?:N\.?\s?I\.?|SC|SO|SL|NC|NL|OC|LP|FC|R0)"

# A company number stated in a registration context, e.g. "Company No. 01234567",
# "Registered in Scotland SC123456". VAT contexts are excluded below.
REG_NO_RE = re.compile(
    r"(?:company|regist(?:ered|ration)|reg\.)[^0-9]{0,40}?"
    r"(?<![A-Za-z])(" + _PREFIX_RE + _SEP + r")?(\d{5,8})(?!\d)", re.I)


def split_company_number(number: str) -> tuple[str, str]:
    """'NI702760' -> ('NI', '702760'); '01234567' -> ('', '01234567')."""
    n = clean_text(number).upper().replace(" ", "")
    if len(n) == 8 and (n[:2].isalpha() or n[:2] == "R0"):
        return n[:2], n[2:]
    return "", n


def ch_number_patterns(company_number: str) -> list[re.Pattern]:
    """Patterns that find THIS company's number anywhere on a page.

    Prefixed numbers tolerate separators ('NI 702760', 'NI-702760', 'N.I. 702760').
    8-digit numbers: exact anywhere; leading-zero-stripped form only near a keyword.
    """
    prefix, digits = split_company_number(company_number)
    if prefix:
        pfx = r"N\.?\s?I\.?" if prefix == "NI" else re.escape(prefix)
        return [re.compile(r"(?<![A-Za-z\d])" + pfx + _SEP + re.escape(digits) + r"(?!\d)", re.I)]
    pats = [re.compile(r"(?<![\dA-Z])" + re.escape(digits) + r"(?![\d])", re.I)]
    stripped = digits.lstrip("0")
    if digits.isdigit() and stripped != digits and len(stripped) >= 5:
        pats.append(re.compile(r"(?:compan|regist|number|\bno\b)[^0-9]{0,40}(?<!\d)"
                               + re.escape(stripped) + r"(?!\d)", re.I))
    return pats


_PREFIX_BEFORE_RE = re.compile(_PREFIX_RE + _SEP + r"$", re.I)


def number_pattern_hit(text: str, company_number: str) -> bool:
    """True if THIS company's number appears on the page (see ch_number_patterns).

    For 8-digit (E&W) targets, digits that directly follow a register prefix are ignored:
    '...NI702760' is a different company from 00702760, not a leading-zero-free 00702760.
    """
    prefix, _ = split_company_number(company_number)
    for pat in ch_number_patterns(company_number):
        for m in pat.finditer(text):
            if prefix:
                return True
            seg = text[max(0, m.start() - 12):m.end()]
            lead = seg[:len(seg) - len(re.search(r"\d+$", seg).group(0))]
            if not _PREFIX_BEFORE_RE.search(lead):
                return True
    return False


def company_numbers_on_page(text: str) -> list[dict]:
    """Company numbers stated in a registration context: raw text, prefix (or ''), digits, position."""
    out = []
    for m in REG_NO_RE.finditer(text):
        if "VAT" in text[max(0, m.start() - 15):m.start() + 5].upper():
            continue   # "VAT registration no ..." is not a company number
        raw_prefix = m.group(1) or ""
        prefix = re.sub(r"[^A-Za-z0-9]", "", raw_prefix).upper()
        digits = m.group(2)
        if prefix and len(digits) > 6:
            continue   # prefixed numbers have exactly 6 digits; anything else is not a CH number
        out.append(dict(raw=m.group(0)[m.group(0).find(raw_prefix or digits):].strip(),
                        prefix=prefix, digits=digits, start=m.start(2), end=m.end(2)))
    return out


def display_company_number(tok: dict) -> str:
    """How a found number is reported: canonical if prefixed or a full 8-digit number;
    otherwise the digits exactly as printed (never padded into a different register entry)."""
    if tok["prefix"]:
        return tok["prefix"] + tok["digits"].zfill(6)
    return tok["digits"]


def registration_numbers_on_page(text: str) -> set[str]:
    return {display_company_number(t) for t in company_numbers_on_page(text)}


def compare_company_number(tok: dict, target: str, text: str) -> str:
    """EXACT | INFERRED_JURISDICTION_CONTEXT | PREFIX_OMITTED_UNCONFIRMED | CONFLICT (rule above)."""
    t_prefix, t_digits = split_company_number(target)
    sig = lambda d: d.lstrip("0") or "0"
    if tok["prefix"]:
        same = tok["prefix"] == t_prefix and tok["digits"].zfill(6) == t_digits
        return "EXACT" if same else "CONFLICT"
    if sig(tok["digits"]) != sig(t_digits):
        return "CONFLICT"
    if not t_prefix:
        return "EXACT"
    jur = JURISDICTION_BY_PREFIX.get(t_prefix)
    window = text[max(0, tok["start"] - JURISDICTION_WINDOW):tok["end"] + JURISDICTION_WINDOW].lower()
    if jur and re.search(jur.replace(" ", r"\s+"), window):
        return "INFERRED_JURISDICTION_CONTEXT"
    return "PREFIX_OMITTED_UNCONFIRMED"


_MATCH_ORDER = ["EXACT", "INFERRED_JURISDICTION_CONTEXT", "PREFIX_OMITTED_UNCONFIRMED"]


def association_evidence(text: str, company_number: str, company_name: str, postcode: str,
                         previous_names: tuple[str, ...] = ()) -> tuple[str, dict]:
    """Grade how strongly a site's text associates it with this company.

    Returns (level, signals). This is ASSOCIATION evidence, not proof that the
    company owns or controls the domain.
    """
    text, company_number = clean_text(text), clean_text(company_number)
    tokens = company_numbers_on_page(text) if company_number else []
    classes = [(t, compare_company_number(t, company_number, text)) for t in tokens]
    pattern_hit = bool(company_number) and number_pattern_hit(text, company_number)
    # Only the printed identifier counts as a number match (D-025); an inferred
    # jurisdiction-context match is tracked separately and capped at MEDIUM.
    number_hit = pattern_hit or any(c == "EXACT" for _, c in classes)
    inferred = not number_hit and any(c == "INFERRED_JURISDICTION_CONTEXT" for _, c in classes)
    found = [c for _, c in classes if c != "CONFLICT"]
    number_match = ("EXACT" if pattern_hit else
                    next((m for m in _MATCH_ORDER if m in found), "NONE"))
    flat = f" {normalise_name(text)} "
    # normalise_name() maps None/NaN/'' to '', which the filter below then drops
    names = [n for n in (normalise_name(x) for x in (company_name, *previous_names)) if n]
    name_hit = any(n and f" {n} " in flat for n in names)
    pc = normalise_postcode(postcode)
    pc_hit = bool(pc) and pc in re.sub(r"\s+", "", text.upper())
    other_numbers = sorted({display_company_number(t) for t, c in classes if c == "CONFLICT"})
    signals = dict(number=number_hit, name=name_hit, postcode=pc_hit,
                   other_company_numbers=";".join(other_numbers), number_match=number_match,
                   company_numbers_seen=";".join(sorted({t["raw"] for t in tokens}))[:200])

    if other_numbers and not number_hit:
        level = "WEAK" if name_hit else "NONE"     # the site says it is a different company
    elif number_hit and name_hit and not other_numbers:
        level = "STRONG"
    elif number_hit or (name_hit and pc_hit) or (inferred and name_hit):
        level = "MEDIUM"                           # incl. number+name on multi-company sites
    elif name_hit or inferred:
        level = "WEAK"
    else:
        level = "NONE"
    return level, signals


EVIDENCE_RANK = {"NONE": 0, "WEAK": 1, "MEDIUM": 2, "STRONG": 3}


def redact(snippet: str) -> str:
    return PHONE_RE.sub("[phone]", EMAIL_RE.sub("[email]", snippet))


@dataclass
class VatCandidate:
    raw: str
    vrn: str
    branch: str
    checksum_valid: bool
    method: str
    context: str


def extract_vat_candidates(text: str, window: int = 100) -> list[VatCandidate]:
    found: dict[str, VatCandidate] = {}
    for base_method, rx in (("vat_keyword", VAT_KEYWORD_RE), ("gb_prefix", GB_PREFIX_RE)):
        for m in rx.finditer(text):
            method = base_method
            raw = m.group(1).strip()
            compact = compact_vat(raw)
            if compact.isdigit() and len(compact) > 12:
                # digits ran into a following number (e.g. a phone): keep the first 9
                compact, method = compact[:9], method + "_truncated"
            if not (compact.isdigit() and len(compact) in (9, 12)):
                continue
            vrn = vrn_core(compact)
            if vrn in found:
                continue
            s, e = max(0, m.start() - window), min(len(text), m.end() + window)
            ctx = redact(re.sub(r"\s+", " ", text[s:e]))
            found[vrn] = VatCandidate(raw, vrn, compact[9:] if len(compact) == 12 else "",
                                      is_valid_vrn(compact), method, ctx)
    return list(found.values())


# ----------------------------------------------------------------------------- fetching
@dataclass
class Page:
    url: str
    final_url: str = ""
    status: int | None = None
    ok: bool = False
    error: str = ""
    text: str = ""
    html: str = ""
    sha256: str = ""
    fetched_at: str = ""
    robots_status: str = ""      # how robots.txt was obtained: FETCHED_2xx / UNAVAILABLE_4xx / UNREACHABLE_*
    robots_basis: str = ""       # WHY fetching was permitted or refused (see ROBOTS_BASIS_*)
    fetch_permitted: bool | None = None  # None = never evaluated; True does NOT imply "allowed by rules"


# --- robots.txt policy (RFC 9309, section 2.3.1) --------------------------------------
# Outcome of retrieving https?://host/robots.txt, cached per origin (scheme + host + port):
#   FETCHED_2xx            -> parse the rules; the most specific (longest) match decides
#                             (Protego implements RFC 9309 matching, independent of the
#                             Python version's urllib.robotparser)
#   UNAVAILABLE_4xx        -> RFC 9309 2.3.1.3: the crawler MAY access any resource.
#                             Recorded as "allowed because robots.txt is unavailable",
#                             NOT as "allowed by robots.txt rules".
#   UNREACHABLE_5xx        -> RFC 9309 2.3.1.4: MUST assume complete disallow.
#   UNREACHABLE_NETWORK:*  -> timeout / DNS / TLS / connection failure / redirect loop:
#                             treated as unreachable -> complete disallow.
#   UNREACHABLE_429        -> stricter than the RFC minimum: "Too Many Requests" is a request
#                             to back off, so the crawler treats it like 5xx (complete disallow).
ROBOTS_MAX_BYTES = 512_000        # RFC 9309 2.5: parse at least 500 KiB
MAX_REDIRECTS = 5                 # RFC 9309 2.3.1.2: follow at least five redirects
ROBOTS_POLICY = ("RFC 9309: 2xx = rules parsed (longest match, Protego); 4xx incl. 401/403 = "
                 "robots.txt unavailable, fetching permitted (NOT 'allowed by rules'); 5xx, 429 "
                 "and network failure = unreachable, all fetching disallowed; robots.txt checked "
                 "for every origin including redirect targets; no http fallback after a robots block")

# Basis labels: the only place where "why fetching is permitted or refused" is spelled out.
ROBOTS_BASIS_RULES_PERMIT = "RULES_PERMIT"                              # robots.txt read; rules permit
ROBOTS_BASIS_RULES_DISALLOW = "RULES_DISALLOW"                          # robots.txt read; rules forbid
ROBOTS_BASIS_UNAVAILABLE = "ROBOTS_UNAVAILABLE_4XX_FETCH_PERMITTED"     # RFC 9309 2.3.1.3
ROBOTS_BASIS_UNREACHABLE = "ROBOTS_UNREACHABLE_FETCH_DISALLOWED"        # RFC 9309 2.3.1.4 (+429)

_UNAVAILABLE = "UNAVAILABLE_FETCH_PERMITTED"


class Fetcher:
    """Polite HTTP client: robots.txt (RFC 9309), identified UA, timeouts, size cap,
    per-host delay (also applied to robots.txt requests), manual redirect handling so
    every redirect target is checked against its own robots.txt."""

    def __init__(self, session=None, delay: float = 1.0):
        import requests  # imported here so offline unit tests don't need network libs
        self.s = session or requests.Session()
        self.s.headers.update({"User-Agent": USER_AGENT, "Accept-Language": "en-GB,en;q=0.8"})
        self.delay = delay
        self._robots: dict[str, tuple[object, str]] = {}   # origin -> (policy, status)
        self._last: dict[str, float] = {}

    # -- politeness ------------------------------------------------------------------
    def _wait(self, host: str) -> None:
        wait = self.delay - (time.time() - self._last.get(host, 0))
        if wait > 0:
            time.sleep(wait)

    def _request(self, url: str, **kw):
        host = urlparse(url).netloc
        self._wait(host)
        try:
            return self.s.get(url, timeout=TIMEOUT, allow_redirects=False, **kw)
        finally:
            self._last[host] = time.time()

    # -- robots.txt ------------------------------------------------------------------
    def _robots_for(self, origin: str) -> tuple[object, str]:
        if origin in self._robots:
            return self._robots[origin]
        from protego import Protego
        url = origin + "/robots.txt"
        try:
            r = None
            for _ in range(MAX_REDIRECTS + 1):
                r = self._request(url)
                if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("Location"):
                    url = urljoin(url, r.headers["Location"])
                    continue
                break
            code = r.status_code
            if code in (301, 302, 303, 307, 308):
                entry = (None, "UNREACHABLE_NETWORK:TooManyRedirects")
            elif 200 <= code < 300:
                body = r.content[:ROBOTS_MAX_BYTES].decode("utf-8", errors="replace")
                entry = (Protego.parse(body), f"FETCHED_{code}")
            elif code == 429:
                entry = (None, "UNREACHABLE_429")
            elif 400 <= code < 500:
                entry = (_UNAVAILABLE, f"UNAVAILABLE_{code}")
            else:                                   # 5xx and anything unexpected
                entry = (None, f"UNREACHABLE_{code}")
        except Exception as exc:                    # timeout, DNS, TLS, connection...
            entry = (None, f"UNREACHABLE_NETWORK:{type(exc).__name__}")
        self._robots[origin] = entry
        return entry

    def robots_decision(self, url: str) -> tuple[bool, str, str, str]:
        """(fetch_permitted, robots_status, robots_basis, skip_reason); skip_reason '' if permitted."""
        p = urlparse(url)
        policy, status = self._robots_for(f"{p.scheme}://{p.netloc}")
        if policy is None:
            return False, status, ROBOTS_BASIS_UNREACHABLE, "ROBOTS_UNREACHABLE_ASSUME_DISALLOW"
        if policy == _UNAVAILABLE:
            return True, status, ROBOTS_BASIS_UNAVAILABLE, ""
        if policy.can_fetch(url, USER_AGENT):
            return True, status, ROBOTS_BASIS_RULES_PERMIT, ""
        return False, status, ROBOTS_BASIS_RULES_DISALLOW, "ROBOTS_DISALLOWED_BY_RULES"

    # -- pages -----------------------------------------------------------------------
    def get(self, url: str) -> Page:
        from bs4 import BeautifulSoup
        page = Page(url=url, fetched_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        try:
            current = url
            for hop in range(MAX_REDIRECTS + 1):
                permitted, status, basis, reason = self.robots_decision(current)
                page.robots_status, page.robots_basis, page.fetch_permitted = status, basis, permitted
                if not permitted:
                    page.final_url = current
                    page.error = reason + ("_AFTER_REDIRECT" if hop else "")
                    return page
                r = self._request(current, stream=True)
                if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("Location"):
                    current = urljoin(current, r.headers["Location"])
                    continue
                break
            else:
                page.error = "TOO_MANY_REDIRECTS"
                return page
            page.status, page.final_url = r.status_code, current
            ctype = r.headers.get("Content-Type", "")
            if "html" not in ctype.lower():
                page.error = f"NOT_HTML:{ctype[:40]}"
                return page
            raw = r.raw.read(MAX_BYTES, decode_content=True)
            page.html = raw.decode(r.encoding or "utf-8", errors="replace")
            page.sha256 = hashlib.sha256(raw).hexdigest()
            soup = BeautifulSoup(page.html, "html.parser")
            for t in soup(["script", "style", "noscript"]):
                t.decompose()
            page.text = re.sub(r"\s+", " ", soup.get_text(" "))
            page.ok = r.status_code == 200
            if not page.ok:
                page.error = f"HTTP_{r.status_code}"
        except Exception as exc:  # network errors are data, not crashes
            page.error = type(exc).__name__
        return page


def legal_links(html: str, base_url: str, limit: int = MAX_LEGAL_PAGES) -> list[str]:
    from bs4 import BeautifulSoup
    host = urlparse(base_url).netloc.removeprefix("www.")
    out: list[str] = []
    for a in BeautifulSoup(html, "html.parser").find_all("a", href=True):
        href = urljoin(base_url, a["href"]).split("#")[0]
        if urlparse(href).netloc.removeprefix("www.") != host:
            continue
        if LEGAL_LINK_RE.search(href) or LEGAL_LINK_RE.search(a.get_text(" ")):
            if href not in out and href.rstrip("/") != base_url.rstrip("/"):
                out.append(href)
        if len(out) >= limit:
            break
    return out


# ----------------------------------------------------------------------------- per company
@dataclass
class CompanyResult:
    sample_id: str
    company_number: str
    company_name: str
    stratum: str
    outcome: str = ""
    best_domain: str = ""
    best_domain_source: str = ""
    evidence: str = "NONE"
    domains_generated: int = 0
    domains_resolved: int = 0
    pages_fetched: int = 0
    seconds: float = 0.0
    n_errors: int = 0                                # exceptions caught inside this company
    error_detail: str = ""                           # "domain: ExcType: message" ; separated
    attempts: list = field(default_factory=list)     # one dict per domain tried
    candidates: list = field(default_factory=list)   # one dict per VAT candidate


def clean_company_row(row: dict) -> dict:
    """Validate and clean one input row once, at the entry point.

    Missing values (None/NaN/'') become '' via clean_text; empty previous names are
    dropped. Raises ValueError if an identifying field is missing, so the caller can
    record a clear INPUT_ERROR instead of running discovery on garbage.
    """
    clean = {k: clean_text(row.get(k)) for k in
             ("sample_id", "company_number", "company_name", "stratum", "postcode")}
    missing = [k for k in ("sample_id", "company_number", "company_name") if not clean[k]]
    if missing:
        raise ValueError(f"missing required field(s): {missing}")
    clean["previous_names"] = tuple(
        n for n in (clean_text(row.get(f"previous_name_{i}")) for i in range(1, 11)) if n)
    return clean


def _process_domain(domain: str, source: str, row: dict, fetcher: Fetcher,
                    res: CompanyResult, att: dict) -> str:
    """Fetch one resolving domain, grade association, extract candidates. Returns evidence."""
    home = fetcher.get(f"https://{domain}/")
    # Fall back to http only for technical failures. If robots.txt blocked the https
    # site (by its rules or because it was unreachable), the crawler does NOT try http: that would
    # sidestep the site's stated or presumed restriction.
    if not home.ok and not home.html and not home.error.startswith("ROBOTS_"):
        home = fetcher.get(f"http://{domain}/")
    att.update(homepage_status=home.status, final_url=home.final_url, error=home.error,
               robots_status=home.robots_status, robots_basis=home.robots_basis,
               homepage_fetch_permitted=home.fetch_permitted)
    tried = [home]
    if home.html and PARKED_RE.search(home.text):
        att["parked"] = True
    elif home.html:
        tried += [fetcher.get(u) for u in legal_links(home.html, home.final_url or home.url)]
    blocked = [p for p in tried if p.error.startswith("ROBOTS_")]
    att["pages_blocked_by_robots"] = len(blocked)
    att["robots_skip_reasons"] = ";".join(sorted({p.error for p in blocked}))
    pages = [p for p in tried if p.html]
    att["pages"] = len(pages)
    res.pages_fetched += len(pages)

    site_text = " ".join(p.text for p in pages)
    if att["parked"]:
        ev, sig = "NONE", {}
    else:
        ev, sig = association_evidence(site_text, row["company_number"], row["company_name"],
                                       row["postcode"], row["previous_names"])
    att["evidence"] = ev
    att.update({f"sig_{k}": v for k, v in sig.items()})
    for p in pages:
        for c in extract_vat_candidates(p.text):
            res.candidates.append(dict(
                sample_id=res.sample_id, company_number=res.company_number, domain=domain,
                domain_source=source, domain_evidence=ev, url=p.final_url or p.url,
                fetched_at=p.fetched_at, page_sha256=p.sha256, raw=c.raw, vrn=c.vrn,
                branch=c.branch, checksum_valid=c.checksum_valid, method=c.method,
                context=c.context))
            att["n_candidates"] += 1
    return ev


def discover_company(row: dict, fetcher: Fetcher, extra_domains: list[str] | None = None) -> CompanyResult:
    """Run route R1 for one company. Never raises for per-domain problems:
    an exception on one domain is recorded on that attempt and on the company
    (n_errors, error_detail), and the remaining domains are still tried."""
    t0 = time.time()
    row = clean_company_row(row)
    res = CompanyResult(row["sample_id"], row["company_number"], row["company_name"], row["stratum"])
    domains = [(d, "wikidata") for d in (extra_domains or [])]
    domains += [(d, "name_guess") for d in domain_candidates(row["company_name"])
                if d not in {x for x, _ in domains}]
    res.domains_generated = len(domains)

    best_rank = -1
    fetched_domains = 0
    errors: list[str] = []
    for domain, source in domains:
        att = dict(sample_id=res.sample_id, domain=domain, source=source, resolves=False,
                   homepage_status=None, final_url="", error="", parked=False,
                   evidence="NONE", pages=0, n_candidates=0, robots_status="",
                   robots_basis="", homepage_fetch_permitted=None, pages_blocked_by_robots=0,
                   robots_skip_reasons="")
        if not resolves(domain):
            res.attempts.append(att)
            continue
        att["resolves"] = True
        res.domains_resolved += 1
        if fetched_domains >= MAX_DOMAINS_TO_FETCH:
            att["error"] = "FETCH_CAP_REACHED"
            res.attempts.append(att)
            continue
        fetched_domains += 1
        try:
            ev = _process_domain(domain, source, row, fetcher, res, att)
        except Exception as exc:          # recorded, never silently dropped
            msg = f"{type(exc).__name__}: {exc}"[:300]
            att["error"] = f"EXCEPTION: {msg}"
            errors.append(f"{domain}: {msg}")
            log.warning("%s %s -> %s", res.sample_id, domain, msg)
            res.attempts.append(att)
            continue
        res.attempts.append(att)
        if EVIDENCE_RANK[ev] > best_rank:
            best_rank = EVIDENCE_RANK[ev]
            res.best_domain, res.best_domain_source, res.evidence = domain, source, ev
        if ev == "STRONG":
            break   # strong association found; stop trying further guesses

    res.n_errors, res.error_detail = len(errors), " ; ".join(errors)
    res.outcome = classify_outcome(res)
    res.seconds = round(time.time() - t0, 1)
    return res


def classify_outcome(res: CompanyResult) -> str:
    """One reason code per company: what the pipeline found, or why nothing was found."""
    associated = [c for c in res.candidates if EVIDENCE_RANK[c["domain_evidence"]] >= 2]
    if any(c["checksum_valid"] for c in associated):
        return "VAT_CANDIDATE_ON_ASSOCIATED_SITE"   # n_errors may still be > 0: see error_detail
    if res.n_errors:
        # An exception means at least one resolving domain was never assessed, so
        # "nothing found" would be unproven. Report the failure explicitly.
        return "PIPELINE_ERROR"
    if any(c["checksum_valid"] for c in res.candidates):
        return "VAT_CANDIDATE_ON_WEAK_SITE"
    if res.candidates:
        return "VAT_CANDIDATE_INVALID_CHECKSUM"
    if res.domains_resolved == 0:
        return "NO_DOMAIN_RESOLVED"
    if EVIDENCE_RANK[res.evidence] >= 2:
        return "ASSOCIATED_SITE_NO_VAT_FOUND"
    if res.pages_fetched == 0:
        fetched = [a for a in res.attempts if a["resolves"] and a["error"] != "FETCH_CAP_REACHED"]
        if fetched and all(a["error"].startswith("ROBOTS_") for a in fetched):
            return "BLOCKED_BY_ROBOTS"          # fetching was deliberately skipped: not "nothing found"
        return "DOMAINS_RESOLVED_FETCH_FAILED"
    return "NO_ASSOCIATED_SITE_FOUND"


def verification_tier(c: dict) -> str:
    """Priority for manual GOV.UK checks (D-003): strongest evidence first."""
    if not c["checksum_valid"]:
        return "T4_invalid_checksum_do_not_check"
    return {"STRONG": "T1", "MEDIUM": "T2", "WEAK": "T3"}.get(c["domain_evidence"], "T3") + (
        "_strong_association" if c["domain_evidence"] == "STRONG" else "")


# ----------------------------------------------------------------------------- Wikidata
WIKIDATA_SPARQL = "https://query.wikidata.org/sparql"


def wikidata_websites(company_numbers: list[str], session=None) -> dict[str, list[str]]:
    """Companies House ID (P2622) -> official website (P856). One query, free, no account."""
    import requests
    s = session or requests.Session()
    values = " ".join(f'"{n}"' for n in company_numbers)
    query = f"""SELECT ?num ?site WHERE {{ VALUES ?num {{ {values} }}
                ?item wdt:P2622 ?num . OPTIONAL {{ ?item wdt:P856 ?site }} }}"""
    r = s.get(WIKIDATA_SPARQL, params={"query": query, "format": "json"},
              headers={"User-Agent": USER_AGENT}, timeout=60)
    r.raise_for_status()
    out: dict[str, list[str]] = {}
    for b in r.json()["results"]["bindings"]:
        site = b.get("site", {}).get("value")
        out.setdefault(b["num"]["value"], [])
        if site:
            host = urlparse(site).netloc.removeprefix("www.")
            if host and host not in out[b["num"]["value"]]:
                out[b["num"]["value"]].append(host)
    return out


# ----------------------------------------------------------------------------- output tables
# Fixed column lists, so that an EMPTY table (e.g. zero VAT candidates) is still written as a
# valid CSV with headers. A header-less 1-byte file breaks pandas.read_csv (EmptyDataError).
SIGNAL_COLUMNS = ["sig_number", "sig_name", "sig_postcode", "sig_other_company_numbers",
                  "sig_number_match", "sig_company_numbers_seen"]
ATTEMPT_COLUMNS = ["sample_id", "domain", "source", "resolves", "homepage_status", "final_url",
                   "error", "parked", "evidence", "pages", "n_candidates", "robots_status",
                   "robots_basis", "homepage_fetch_permitted", "pages_blocked_by_robots",
                   "robots_skip_reasons", *SIGNAL_COLUMNS]
CANDIDATE_COLUMNS = ["candidate_id", "sample_id", "company_number", "domain", "domain_source",
                     "domain_evidence", "url", "fetched_at", "page_sha256", "raw", "vrn", "branch",
                     "checksum_valid", "method", "context", "verification_tier"]


def _frame(rows: list[dict], columns: list[str]):
    import pandas as pd
    df = pd.DataFrame(rows)
    extra = [c for c in df.columns if c not in columns]       # never silently drop data
    return df.reindex(columns=columns + extra)


def attempts_frame(results: list[CompanyResult]):
    return _frame([a for r in results for a in r.attempts], ATTEMPT_COLUMNS)


def candidates_frame(results: list[CompanyResult]):
    """All VAT candidates with candidate_id and verification_tier; empty -> headers only."""
    rows = [dict(c) for r in results for c in r.candidates]
    for i, c in enumerate(rows, 1):
        c["candidate_id"] = f"C{i:04d}"
        c["verification_tier"] = verification_tier(c)
    return _frame(rows, CANDIDATE_COLUMNS)
