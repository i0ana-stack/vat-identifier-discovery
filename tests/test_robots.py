"""robots.txt handling (vatdisc 0.1.2, D-020): RFC 9309 section 2.3.1 plus redirect checks.

A fake HTTP session lets us control exactly what robots.txt returns and verify which
URLs were (and were NOT) requested.
"""
import time

import pytest
import requests

pytest.importorskip("protego")   # NB02 installs it; elsewhere these tests skip rather than fail

from vatdisc import discover_web as dw

UA_OK_HTML = b"<html><body>Hello</body></html>"


class _Raw:
    def __init__(self, body): self.body = body
    def read(self, n, decode_content=True): return self.body[:n]


class Resp:
    def __init__(self, status=200, body=b"", ctype="text/html", location=None):
        self.status_code, self.content = status, body
        self.text = body.decode("utf-8", "replace")
        self.headers = {"Content-Type": ctype}
        if location:
            self.headers["Location"] = location
        self.encoding, self.raw = "utf-8", _Raw(body)


class Session:
    def __init__(self, routes):
        self.routes, self.headers, self.calls = routes, {}, []

    def get(self, url, timeout=None, allow_redirects=True, stream=False):
        assert allow_redirects is False, "fetcher must handle redirects itself"
        self.calls.append((url, time.time()))
        r = self.routes.get(url, Resp(404))
        if isinstance(r, Exception):
            raise r
        return r

    def urls(self):
        return [u for u, _ in self.calls]


def fetcher(routes, delay=0.0):
    s = Session(routes)
    return dw.Fetcher(session=s, delay=delay), s


HOME = "https://x.example/"
ROBOTS = "https://x.example/robots.txt"


def test_2xx_rules_are_applied():
    f, s = fetcher({ROBOTS: Resp(200, b"User-agent: *\nDisallow: /private\n", "text/plain"),
                    HOME: Resp(200, UA_OK_HTML)})
    assert f.get(HOME).ok
    p = f.get("https://x.example/private/a")
    assert p.error == "ROBOTS_DISALLOWED_BY_RULES" and p.fetch_permitted is False
    assert p.robots_status == "FETCHED_200" and p.robots_basis == "RULES_DISALLOW"
    assert "https://x.example/private/a" not in s.urls()
    assert f.get(HOME).robots_basis == "RULES_PERMIT"


def test_longest_match_wins_rfc9309():
    # A first-match parser would allow /private here; RFC 9309 says the longer rule wins.
    f, s = fetcher({ROBOTS: Resp(200, b"User-agent: *\nAllow: /\nDisallow: /private\n", "text/plain")})
    assert f.get("https://x.example/private").error == "ROBOTS_DISALLOWED_BY_RULES"


def test_agent_specific_group_applies_to_us():
    body = b"User-agent: *\nAllow: /\n\nUser-agent: vatdisc-research\nDisallow: /\n"
    f, s = fetcher({ROBOTS: Resp(200, body, "text/plain"), HOME: Resp(200, UA_OK_HTML)})
    assert f.get(HOME).error == "ROBOTS_DISALLOWED_BY_RULES" and HOME not in s.urls()


@pytest.mark.parametrize("code", [400, 401, 403, 404, 410])
def test_4xx_unavailable_allows_but_is_labelled_unavailable(code):
    f, s = fetcher({ROBOTS: Resp(code), HOME: Resp(200, UA_OK_HTML)})
    p = f.get(HOME)
    assert p.ok and p.fetch_permitted is True
    # recorded as "unavailable, fetching permitted", never as "allowed by robots rules"
    assert p.robots_status == f"UNAVAILABLE_{code}"
    assert p.robots_basis == "ROBOTS_UNAVAILABLE_4XX_FETCH_PERMITTED"
    assert "RULES" not in p.robots_basis and "FETCHED" not in p.robots_status


@pytest.mark.parametrize("code", [500, 502, 503, 504])
def test_5xx_unreachable_disallows_everything(code):
    f, s = fetcher({ROBOTS: Resp(code), HOME: Resp(200, UA_OK_HTML)})
    p = f.get(HOME)
    assert not p.ok and p.html == "" and p.fetch_permitted is False
    assert p.robots_basis == "ROBOTS_UNREACHABLE_FETCH_DISALLOWED"
    assert p.error == "ROBOTS_UNREACHABLE_ASSUME_DISALLOW" and p.robots_status == f"UNREACHABLE_{code}"
    assert HOME not in s.urls()                       # the page was never requested


def test_429_treated_as_unreachable_conservatively():
    f, s = fetcher({ROBOTS: Resp(429), HOME: Resp(200, UA_OK_HTML)})
    p = f.get(HOME)
    assert p.error == "ROBOTS_UNREACHABLE_ASSUME_DISALLOW" and HOME not in s.urls()
    assert p.robots_status == "UNREACHABLE_429" and p.robots_basis == "ROBOTS_UNREACHABLE_FETCH_DISALLOWED"


@pytest.mark.parametrize("exc", [requests.exceptions.ConnectionError("x"),
                                 requests.exceptions.Timeout("x"),
                                 requests.exceptions.SSLError("x"),
                                 OSError("x")])
def test_network_failure_disallows_everything(exc):
    f, s = fetcher({ROBOTS: exc, HOME: Resp(200, UA_OK_HTML)})
    p = f.get(HOME)
    assert p.error == "ROBOTS_UNREACHABLE_ASSUME_DISALLOW" and p.fetch_permitted is False
    assert p.robots_basis == "ROBOTS_UNREACHABLE_FETCH_DISALLOWED"
    assert p.robots_status == f"UNREACHABLE_NETWORK:{type(exc).__name__}"
    assert HOME not in s.urls() and p.html == ""


def test_robots_redirect_followed_then_rules_applied():
    f, s = fetcher({ROBOTS: Resp(301, location="https://www.x.example/robots.txt"),
                    "https://www.x.example/robots.txt": Resp(200, b"User-agent: *\nDisallow: /\n", "text/plain")})
    assert f.get(HOME).error == "ROBOTS_DISALLOWED_BY_RULES"


def test_robots_redirect_loop_is_unreachable():
    f, s = fetcher({ROBOTS: Resp(301, location=ROBOTS), HOME: Resp(200, UA_OK_HTML)})
    p = f.get(HOME)
    assert p.error == "ROBOTS_UNREACHABLE_ASSUME_DISALLOW" and HOME not in s.urls()


def test_page_redirect_target_checked_against_its_own_robots():
    target = "https://other.example/"
    f, s = fetcher({ROBOTS: Resp(404), HOME: Resp(301, location=target),
                    "https://other.example/robots.txt": Resp(200, b"User-agent: *\nDisallow: /\n", "text/plain"),
                    target: Resp(200, UA_OK_HTML)})
    p = f.get(HOME)
    assert p.error == "ROBOTS_DISALLOWED_BY_RULES_AFTER_REDIRECT"
    assert target not in s.urls()                     # redirect target never fetched


def test_robots_fetched_once_per_origin():
    f, s = fetcher({ROBOTS: Resp(404), HOME: Resp(200, UA_OK_HTML),
                    "https://x.example/contact": Resp(200, UA_OK_HTML)})
    f.get(HOME); f.get("https://x.example/contact")
    assert s.urls().count(ROBOTS) == 1


def test_delay_applies_between_robots_and_page():
    f, s = fetcher({ROBOTS: Resp(404), HOME: Resp(200, UA_OK_HTML)}, delay=0.2)
    f.get(HOME)
    (_, t_robots), (_, t_home) = s.calls[0], s.calls[1]
    assert t_home - t_robots >= 0.19


# ---- integration with discover_company ----------------------------------------------
ROW = dict(sample_id="UK9", company_number="01234567", company_name="X EXAMPLE LTD",
           stratum="S3_small", postcode="LS1 1AA")


def _resolve_only(monkeypatch, domain):
    monkeypatch.setattr(dw, "resolves", lambda d: d == domain)
    monkeypatch.setattr(dw, "domain_candidates", lambda name: [domain])


def test_no_http_fallback_after_robots_block(monkeypatch):
    _resolve_only(monkeypatch, "x.example")
    f, s = fetcher({ROBOTS: Resp(503), "http://x.example/robots.txt": Resp(404),
                    "http://x.example/": Resp(200, UA_OK_HTML)})
    r = dw.discover_company(ROW, f)
    assert not any(u.startswith("http://") for u in s.urls())     # http never tried
    a = [x for x in r.attempts if x["resolves"]][0]
    assert a["robots_status"] == "UNREACHABLE_503" and a["homepage_fetch_permitted"] is False
    assert a["robots_basis"] == "ROBOTS_UNREACHABLE_FETCH_DISALLOWED"
    assert a["pages_blocked_by_robots"] == 1
    assert a["robots_skip_reasons"] == "ROBOTS_UNREACHABLE_ASSUME_DISALLOW"
    assert r.outcome == "BLOCKED_BY_ROBOTS"           # not "nothing found", not "fetch failed"


def test_legal_page_blocked_is_counted(monkeypatch):
    _resolve_only(monkeypatch, "x.example")
    home = b"<html><body>X Example Ltd <a href='/contact'>Contact</a><a href='/terms'>Terms</a></body></html>"
    f, s = fetcher({ROBOTS: Resp(200, b"User-agent: *\nDisallow: /terms\n", "text/plain"),
                    HOME: Resp(200, home), "https://x.example/contact": Resp(200, UA_OK_HTML)})
    r = dw.discover_company(ROW, f)
    a = [x for x in r.attempts if x["resolves"]][0]
    assert a["pages"] == 2 and a["pages_blocked_by_robots"] == 1
    assert a["robots_skip_reasons"] == "ROBOTS_DISALLOWED_BY_RULES"
    assert "https://x.example/terms" not in s.urls()


def test_http_fallback_still_used_for_technical_failure(monkeypatch):
    _resolve_only(monkeypatch, "x.example")
    f, s = fetcher({ROBOTS: Resp(404), HOME: requests.exceptions.SSLError("bad cert"),
                    "http://x.example/robots.txt": Resp(404),
                    "http://x.example/": Resp(200, b"<html><body>X Example Ltd</body></html>")})
    r = dw.discover_company(ROW, f)
    assert "http://x.example/" in s.urls() and r.pages_fetched == 1
