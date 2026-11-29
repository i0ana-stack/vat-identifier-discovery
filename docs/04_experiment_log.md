# 04 — Experiment Log

Each entry records what was run, where, what came back, and the resulting number. **Where** is either *TL workspace* (Claude's sandbox: no general internet access, real input files) or *Colab* (Veronica's runs), or *Manual browser review* (Veronica, by hand; EXP-021).

> **Status overview (2026-11-23).** Live discovery evidence comes **only** from Colab runs.
> | Run / test | Kind | Status | Counts as a discovery result? |
> |---|---|---|---|
> | EXP-012 pilot run 1 (vatdisc 0.1.0) | Live, Colab | ❌ Failed (NaN bug) | **No**: preserved as a failed run |
> | EXP-015 pilot run 2 (vatdisc 0.1.1, nb02-rev2) | Live, Colab | ✅ Completed | **Yes, descriptive only** for the 20 pilot companies; not a population estimate; robots caveat in EXP-017 |
> | EXP-016 nb02-rev3 validation | **Simulated web**, TL workspace | ✅ Passed | **No**: tests the notebook's machinery only |
> | EXP-017 robots.txt correction (vatdisc 0.1.2, nb02-rev4) | Unit tests + **simulated web** | ✅ Passed | **No** |
> | EXP-018 pilot run 3 (vatdisc 0.1.2, nb02-rev4), `run_20261123T174111Z` | Live, Colab | ✅ Completed; **2 defects found** (EXP-019) | Yes, descriptive, for these 20 companies; one company's evidence grade was understated by the defect; superseded by EXP-020 |
> | EXP-019 fixes (vatdisc 0.1.3, nb02-rev5; inferred-match cap D-025) | Unit tests + **simulated web** | ✅ Passed | **No** |
> | EXP-020 pilot run 4 (vatdisc 0.1.3, nb02-rev5), `run_20261123T183608Z` | Live, Colab | ✅ **Completed: authoritative pilot**. Run 3 vs run 4 difference explained in the addendum; runtime 14 s wall time for 20 companies | **Yes, descriptive only**, for these 20 companies; 0 VAT candidates, so nothing to verify |
> | EXP-021 exploratory manual review, 3 pilot companies (post hoc) | Manual browser review (Veronica) | 🟡 Partial: closed with reduced scope (D-026); **not** a completed E13 audit | **No**: qualitative case notes only; not combined with EXP-020; no recall, false-negative rate or precision |
> | EXP-022 · failed attempt (excluded), `run_20261123T213533Z` (mode `full`, vatdisc 0.1.3, `MAX_WORKERS` 6) | Live, Colab | ❌ Failed: `protego` missing; fetch operations failed; manifest status `running` | **No**: excluded execution failure; never combined with the valid run |
> | **EXP-022 full 400-company run (vatdisc 0.1.3, nb02-rev5), `run_20261123T215449Z`** | Live, Colab | 🟡 **Processing complete, NOT finalised:** 400/400 companies processed and checkpointed; the four final result CSVs were never written; manifest status `running` (corrected 2026-11-24) | **Yes, with a caveat:** a population-level weighted estimate of **candidate discovery yield**, from figures whose derivation from the checkpoint records is not yet documented. **No VAT number verified**; precision, recall and false-positive rate **not measured** |
> | **EXP-023 manual HMRC verification + entity attribution** of the 9 distinct EXP-022 candidate numbers | Manual GOV.UK checks (Veronica), 2026-11-24 | ✅ Completed: **9/9 HMRC-VALID**; attribution **2 MATCH · 4 AMBIGUOUS · 3 MISMATCH** (D-027) | **Yes, descriptive:** observed proportions in the verified candidate set only; no precision, recall, false-negative rate, population false-positive rate or prevalence |
> | **EXP-024 Germany website experiment** (10 large listed companies, convenience sample) | Colab (Veronica); documented 2026-11-24 | ✅ Completed: 26 page attempts, 22 retrieved; homepages 6 × HTTP 200, 3 × HTTP 403, 1 robots-disallowed; **2 USt-IdNr. candidates** (BASF, Fraport); 0 W-IdNr. | **Descriptive only (2/10):** not representative; **VIES (manual, 24 Nov): both VALID; name and address not returned**, so holder identity unconfirmed; ~~**original extraction code not preserved**; an independent reproduction~~ *(revised 2026-11-26)* **plausible original extraction code recovered** in the working notebook (exact revision unverified); a separately implemented reproduction using the same rules (not methodologically independent) from the preserved HTML matches exactly (2/2) |
> | **EXP-025 Norway technical prototype** (public Enhetsregisteret API) | Veronica; documented 2026-11-24 | ✅ Completed: 60 records (50 main entities extracted of 409,095 API-reported; 5/5 sub-entities with parents resolved); 60/60 pass modulus 11 | **Technical feasibility only:** not a random sample, coverage estimate or VAT verification |

---

### EXP-001: Companies House archive inventory · 2026-11-20 · TL workspace · ✅
- **Ran:** extracted the 7 ZIPs; DuckDB `read_csv(all_varchar)` across all parts; profiling queries (`scripts/profile_ch.py`).
- **Got:**
  - 5,711,779 records; 55 columns; 0 duplicate company numbers; no dissolution dates (live-only snapshot).
  - Active: 5,179,256. Dormant accounts: 623,597. "None Supplied" SIC: 231,826. Missing postcode: 91,734. NULL country: 889,683.
- **Number:** frame of 4,212,539 companies (see EXP-004).

### EXP-002: Row-count discrepancy in part 4 · 2026-11-20 · TL workspace · ✅ resolved
- **Expected:** the same record count from two parsers.
- **Got:** DuckDB 849,998 vs Python `csv` 849,999. Diagnosis: one blank line (parsed by `csv` as an empty record) and one company (09056746) whose quoted name spans two lines.
- **Conclusion:** DuckDB is correct. Lesson: count *records*, not *lines*, and check for empty rows.

### EXP-003: Can the TL workspace reach HMRC? · 2026-11-20 · TL workspace · ❌ (environment limit)
- **Ran:** `curl` to `api.service.hmrc.gov.uk/organisations/vat/check-vat-number/lookup/123456789` with v1.0 and v2.0 `Accept` headers.
- **Got:** `CONNECT tunnel failed, response 403` from the workspace proxy. The request never reached HMRC.
- **Conclusion:** this is a limit of the available tooling, not a property of HMRC. All networked work runs in Colab.

### EXP-004: Ingest, frame and sample (Notebook 01) · 2026-11-20 · TL workspace · ✅
- **Ran:** `notebooks/01_companies_house_ingest_and_sample.ipynb`, end to end via `nbconvert --execute`. The outputs are saved inside the notebook.
- **Got:**
  - All ingest checks passed; Parquet written in ~25 s.
  - Frame 4,212,539: S1 1,129,631 · S2 1,591,862 · S3 1,358,986 · S4 131,281 · OTHER 779 (excluded).
  - 400 companies sampled.
  - Weighted sample vs frame: jurisdiction E&W 91.4% vs 93.2%; SIC section G 13.2% vs 14.1%; F 15.1% vs 11.1%. These differences are within what n = 400 allows. J is under-represented: 6.9% vs 9.3%.
- **Number:** sample fingerprint `b9306ff540e47e41eb24cb196429c2c23d9f8237e219739e9fa47637fd065906`.
- **Colab reproduction (2026-11-23, Veronica):** Notebook 01 executed in Colab, processed 5,711,779 records, and the sample fingerprint **matched** (`b9306ff5…5906`). Reported by Veronica; the TL has not inspected the Colab notebook output.

### EXP-005: VAT checksum validator · 2026-11-20 · TL workspace · ✅
- **Ran:** `pytest`, 20 tests.
- **Got:**
  - Known valid examples pass; known invalid examples fail.
  - Both check-digit schemes are generated and validated.
  - **0 disagreements with python-stdnum on 50,000 random 9-digit numbers.**
  - Random 9-digit strings pass at between 2% and 4% (the test asserts this range).
- **Conclusion:** the checksum filters out ~97% of random digit strings (phone numbers, invoice IDs) before any manual verification effort is spent.

### EXP-006: £0 verification routes (desk research) · 2026-11-20 · ✅
- **Expected:** a free, immediate API route to HMRC verification.
- **Got:**
  - HMRC's open v1.0 VAT API was switched off on 17 Feb 2025.
  - v2.0 requires OAuth application credentials, and production review takes up to 10 working days.
  - The sandbox returns mock data only.
- **Conclusion:** dead end within the project constraints. **Manual GOV.UK checks** are the route (D-003).

### EXP-007: £0 automated search routes (desk research) · 2026-11-20 · ✅
- **Expected:** at least one free, card-free, terms-compliant web search API.
- **Got:**
  - Google Custom Search JSON API: closed to new customers; ends 1 Jan 2027.
  - Brave Search API: monthly free credit, but a payment card is required.
  - DuckDuckGo HTML endpoint: the terms do not allow automated use.
- **Conclusion:** **no automated search route at £0.** This is itself a Part 1 finding. Search engines are the natural discovery tool for this problem, so a production system must budget for a paid search or SERP API (Part 3).

### EXP-008: Who are the 779 `OTHER` companies? · 2026-11-20 · TL workspace · ✅
- **Ran:** a frame query on stratum = OTHER.
- **Got:** all 779 are "ACCOUNTS TYPE NOT AVAILABLE": 757 private Ltd, 22 PLC, incorporated 1869–2000.
- **Number:** 0.0185% of the frame, so full-frame bounds are at most ±0.02 pp → D-011.

### EXP-009: Precision of the stratified design · 2026-11-20 · TL workspace · ✅
- **Ran:** `estimate.worst_case_margin` and `kish_deff` (NB01 §6b); 6 unit tests check the formulas against hand calculations.
- **Got:**
  - Worst-case 95% half-width ±5.57 pp; at p = 0.10 it is ±3.34 pp.
  - Kish deff 1.279, giving an effective n of 313.
- **Conclusion:** the earlier "about ±5pp" claim was unsupported and is corrected (D-012).

### EXP-010: Can the TL workspace reach the open web? · 2026-11-20 · TL workspace · ❌ (environment limit)
- **Ran:** `curl` to gov.uk, Wikidata, Common Crawl and example domains; a Python DNS lookup.
- **Got:** every request failed, and DNS lookups failed ("Name or service not known").
- **Conclusion:** **all discovery runs happen in Colab.** In the TL workspace, NB02 logic is tested offline only.

### EXP-011: Discovery logic, offline tests · 2026-11-20 · TL workspace · ✅
- **Ran:** `pytest`, 43 tests in total. 17 cover discovery: VAT formats, phone-number exclusion, truncation, redaction, association-evidence levels, legal-link extraction, parked pages, outcome codes, and **an end-to-end run with a fake web** in which a look-alike domain carrying another firm's VAT number is fetched first.
- **Got:** 43/43 pass. In the look-alike test, the wrong number is kept but tagged WEAK (tier T3), and the correct number is STRONG (T1). *Superseded by EXP-013: the grading rules changed.*
- **One bug found and fixed:** a VAT number written directly before a phone number merged into a single over-long digit string and was lost. The extractor now keeps the first 9 digits and tags the method `_truncated`.
- **Not yet known:** live behaviour on real websites → **EXP-012 (pilot), to be run in Colab.**

### EXP-013: Association-evidence grading after D-017 · 2026-11-20 · TL workspace · ✅
- **Change:** "ownership proof" → **company-domain association evidence**. A company number alone can no longer give STRONG: STRONG needs number + registered or previous name, and no conflicting company number on the site.
- **Ran:** `pytest`, **49 tests** (6 new). The cases are:
  - Number only → MEDIUM.
  - A page stating a different company number → WEAK or NONE.
  - A group site listing several numbers → MEDIUM.
  - A previous company name counts as the name.
  - A "VAT registration no." is not read as a company number.
  - **End-to-end:** a look-alike domain that displays the target company number under another firm's name is graded MEDIUM, so the pipeline does **not** stop there and goes on to grade the real site STRONG.
- **Got:** 49/49 pass.
- **Limit:** a site that copies *both* the target number and name would still grade STRONG. That is why STRONG is association evidence, not proof, and why every candidate still goes through HMRC verification and HMRC-name/postcode entity matching.

### EXP-012: Pilot run 1, Notebook 02 in Colab · 2026-11-23 · Colab (Veronica) · ❌ FAILED (preserved, not a pilot result)
- **Code version:** vatdisc 0.1.0 (before the fix). **Targets:** the 20 pilot companies (D-013).
- **Got (as reported by Veronica):**
  - **10 × `PIPELINE_ERROR`** and **10 × `NO_DOMAIN_RESOLVED`**.
  - **0 resolved domains** in `domain_attempts.csv`.
  - **0 VAT candidates**.
- **Error:** `AttributeError: 'float' object has no attribute 'upper'` at `discover_web.py:148` → `normalise.py:48`.
- **Root cause (EXP-014):**
  - pandas reads empty CSV cells as float NaN even with `dtype=str`. NaN is truthy, so `if n` let it through to `.upper()`.
  - The affected fields are `previous_name_1..10`: `previous_name_1` is missing for 346 of 400 companies; `previous_name_4..10` for all 400. `company_name`, `company_number` and `postcode` had no missing values.
- **How to read the numbers (inference from the code, not from the run's files):**
  - The crash happens inside `association_evidence()`, which runs only after a domain has **resolved** and is not parked. So each of the 10 errored companies had **at least one resolving domain**.
  - The notebook's error handler then replaced each errored company with an empty result, discarding its domain attempts. The "0 resolved domains" is therefore an **artifact of the error handling**, not a finding.
  - The 10 `NO_DOMAIN_RESOLVED` outcomes never reached the faulty code. They are likely genuine, but they are **not used** as results; run 2 regenerates them.
- **Conclusion:** this run says **nothing** about whether the discovery method works. Its outputs are kept as `data/results/pilot/run1_20261123_failed/` (renamed by Veronica) and excluded from every reported metric.

### EXP-014: Fix and verification of the run-1 bug · 2026-11-23 · TL workspace · ✅
- **Reproduced:** the previous code (v0.1.0), called as run 1 called it (`previous_names` containing NaN), raises the same `AttributeError` at the same lines (148, 48).
- **Fix (vatdisc 0.1.1):**
  - `normalise.clean_text()` is the single place where None, NaN, numpy NaN, pandas NA/NaT, inf and blank strings become `''` (never `"NAN"`). All normalisers go through it.
  - `discover_web.clean_company_row()` cleans each input row once and drops empty previous names. A missing identifier raises a clear `ValueError` (→ `INPUT_ERROR`).
  - Per-domain processing is isolated in `try/except`. An exception is recorded on that domain attempt (`EXCEPTION: …`) and on the company (`n_errors`, `error_detail`). The remaining domains are still tried, and partial results are kept.
  - `classify_outcome`: any error without a VAT candidate on an associated site gives **`PIPELINE_ERROR`**, never a "nothing found" code.
  - NB02 reads the CSV with `keep_default_na=False`. Each run writes to its own folder (`run_<UTC>`) with `run_manifest.json` and `pipeline_errors.csv`, and asserts that every target company appears in the results.
- **Tests:** **83/83 pass**. 34 are new: missing-value types; ordinary and numeric names; previous-name lists with missing entries; the exact failing call; rows built exactly as NB02 builds them; an exception on one domain is recorded and does not block the next.
- **Notebook check:** NB02's own code cells were run against the real 20 pilot companies with a **simulated** web (one site, one failing domain). Result: 20/20 companies present, 1 `PIPELINE_ERROR` with its detail, 2 resolved domains counted correctly, manifest and error file written.
- **Not shown by this:** anything about real websites. That is pilot run 2.
- **Unchanged (by design):** the pilot selection, sample, domain-generation rules, evidence grading and VAT extraction.

### EXP-015: Pilot run 2, Notebook 02 (rev2) in Colab · 2026-11-23 · Colab (Veronica) · ✅ COMPLETED (live)
- **Code:** vatdisc 0.1.1 with nb02-rev2. Inferred from the rev2 version guard, which refuses anything older than 0.1.1. The TL has not inspected the run manifest.
- **Targets:** the 20 pilot companies (D-013).
- **Got (as reported by Veronica):**

| Measure | Value |
|---|---|
| Domain attempts | **193** |
| Resolved domains | **14** |
| VAT candidates | **0** |
| Outcomes | **10 × `NO_DOMAIN_RESOLVED`**, **9 × `NO_ASSOCIATED_SITE_FOUND`**, **1 × `ASSOCIATED_SITE_NO_VAT_FOUND`** |
| Companies with domain-attempt errors | 5 |

- **The 5 domain-attempt errors:** their nature is **not verified by the TL**. No outcome is `PIPELINE_ERROR`, which in 0.1.1 means no code exception occurred, so these are most likely fetch-level errors recorded per domain (HTTP status, TLS or connection failure, robots block). To confirm from `domain_attempts.csv`.
- **HMRC API probe (E0, live):** v1.0 → **404 `MATCHING_RESOURCE_NOT_FOUND`**; v2.0 → **401 `MISSING_CREDENTIALS`**. Consistent with v1.0 being switched off and v2.0 needing OAuth credentials. **No HMRC Developer Hub account or credentials were created.**
- **Tests in Colab:** Veronica reports **49 passed**. vatdisc 0.1.1 has 83 tests, so the `tests/` folder used was probably an older copy. **Unresolved**; nb02-rev3 onwards stops unless the expected count passes.
- **Manual corroboration (Veronica):** Classic Comic Store Limited's contact page shows its registered company number and registered office. This is consistent with the pipeline's **STRONG** company-domain association for that company. The pipeline extracted **no VAT candidate** from the site.
- **Interpretation: a descriptive, exploratory pilot result, not a population estimate.**
  - **0 of 20** pilot companies yielded a VAT candidate. That is **0 of 5 in each stratum**.
  - Among the 10 companies with at least one resolving domain, 0 of 10 yielded a candidate.
  - **No confidence interval and no population estimate are reported from the pilot.** The 20 companies were chosen to exercise the pipeline (5 per stratum, equal allocation, unweighted), not to estimate coverage. Because of the equal allocation across strata, a simple binomial interval would treat them as a simple random sample of one population, which they are not, and would be potentially misleading.
  - Population-level estimates (stratified estimator, design weights, stratified variance; docs/05 §6) are reserved for the full 400-company sample.
  - 10 companies having at least one resolving domain matches the run-1 inference that the 10 crashed companies had resolving domains. The company IDs **have not been compared**.
- **Caveat (found later, EXP-017):** run 2 used the pre-0.1.2 robots handling. Pages could have been fetched when robots.txt returned 5xx or was unreachable, and redirect targets were not checked against their own robots.txt. Run 2's logs do not record robots status, so **whether this happened cannot be determined**. Run 2's numbers stand, with this caveat attached.
- **Not established:** that the method works or fails at scale. That needs the full run.

### EXP-016: nb02-rev3 machinery validation · 2026-11-23 · TL workspace · ✅ (SIMULATED WEB, not discovery evidence)
- **Ran:** Notebook 02 rev3's own code cells on the real sample, with DNS and HTTP **simulated**: one fake site carrying a VAT number, one fake failing domain, everything else unresolvable.
- **Checked:**
  - 83/83 tests ran before any web step.
  - The fingerprint guard stops on a changed company number, and the pilot-ID guard on a changed sample ID.
  - Full mode needs `CONFIRM_FULL_RUN`; `MAX_WORKERS > 6` is refused.
  - A simulated disconnect after 7 companies, then resume, gave 20 unique results in the same folder, with no duplicates.
  - Resuming a completed run is refused.
  - Full mode gave 400 results; every run got its own timestamped folder; the manifest held all required fields.
  - Repository path auto-detection works for the nested and flat Drive layouts, and stops when both or neither exist.
- **Not shown:** anything about real websites. The "1 VAT candidate" in these runs is a **fabricated test page**, not a finding.

### EXP-017: robots.txt correction (vatdisc 0.1.2, nb02-rev4) · 2026-11-23 · TL workspace · ✅ (unit tests + SIMULATED web)
- **Problems found in 0.1.1 (by code review, then demonstrated):**
  1. When robots.txt returned **5xx or could not be reached**, all pages were treated as **allowed**. RFC 9309 §2.3.1.4 requires complete disallow. Demonstrated: 0.1.1 fetched the page after a robots.txt 503 and after a connection error.
  2. **Redirect targets** were fetched without checking the target origin's robots.txt.
  3. After a robots block on https, the code could **fall back to http**.
  4. Robots decisions were **not recorded**: blocked legal pages disappeared silently.
  5. Rule matching relied on Python's `urllib.robotparser`, whose behaviour has changed between Python versions. The Python 3.13 build uses longest match; Colab's version was not verified.
- **Fix:**
  - 2xx: parse with **Protego** (RFC 9309 longest match; free, open source).
  - 4xx, **including 401/403**: robots.txt *unavailable*, so **fetching is permitted** (§2.3.1.3). Recorded as status `UNAVAILABLE_4xx` with basis `ROBOTS_UNAVAILABLE_4XX_FETCH_PERMITTED`, **never** as "allowed by robots rules". Confirmed by Veronica, 2026-11-23 19:09.
  - 5xx, network failure or redirect loop: `UNREACHABLE_*`, complete disallow.
  - 429: treated as unreachable (stricter than the RFC minimum).
  - Redirects followed manually, with robots.txt checked per origin.
  - No http fallback after a robots block.
  - Per-host delay also applied to robots.txt requests.
  - Each domain attempt records `robots_status` (how robots.txt was obtained), **`robots_basis`** (why fetching was permitted or refused: `RULES_PERMIT` / `RULES_DISALLOW` / `ROBOTS_UNAVAILABLE_4XX_FETCH_PERMITTED` / `ROBOTS_UNREACHABLE_FETCH_DISALLOWED`), `homepage_fetch_permitted`, `pages_blocked_by_robots` and `robots_skip_reasons`. Only an actually parsed robots.txt can produce a `RULES_…` basis; tests assert that a 4xx can never carry one.
  - New outcome **`BLOCKED_BY_ROBOTS`**, so a company excluded from fetching is never reported as "nothing found".
- **Tests:** **108/108 pass** (25 new). Without Protego installed, the robots tests skip (83 passed, 1 skipped), and Notebook 02's 108-test guard then stops the run.
- **Simulated notebook run (rev4, real 0.1.2 Fetcher, fake HTTP session):** a site whose robots.txt returns 503 was blocked, its homepage was **never requested**, no http fallback occurred, the outcome was `BLOCKED_BY_ROBOTS`, and the manifest counted it. Resume, guards, full mode and separate folders behaved as in EXP-016. **Simulated; not discovery evidence.**
- **No false compliance claim:** when robots.txt cannot be retrieved, the attempt is recorded as `UNREACHABLE_*` with nothing fetched. It is not recorded as "checked and allowed".

### EXP-018: Pilot run 3, Notebook 02 rev4 in Colab · 2026-11-23 · Colab (Veronica) · ✅ COMPLETED (live) · `run_20261123T174111Z`
- **Code:** vatdisc 0.1.2, nb02-rev4, `MODE="pilot"`, the same 20 companies. The run folder and manifest are **preserved unchanged**.
- **Aggregate results (as reported by Veronica on 2026-11-23; the TL has not inspected the run files):** **193** domain attempts, **14** resolved domains, **1** company with STRONG association evidence, **0** VAT candidates. The full outcome and robots breakdown for this run was not transcribed. Comparison with run 4 in EXP-020.
- **Defect 1, observed by Veronica (company-number normalisation):**
  - MR FUDGESTO LTD (`NI702760`) had signals name=True, postcode=True, number=False, other_numbers=`00702760`, giving **WEAK**.
  - The site's number had been zero-padded into the England & Wales format `00702760`, then treated as a *different* company.
  - Analysis and fix in EXP-019.
  - **Effect on this run:** that company's association grade is **understated**. It was not upgraded retrospectively; a re-run is needed to re-grade it.
- **Defect 2, observed by Veronica (empty output file):** with zero candidates, `vat_candidates.csv` was written as a **1-byte, header-less file**, and `pandas.read_csv` raises `EmptyDataError`. The run's result (0 candidates) is unaffected; only the file format was wrong. The file is preserved as produced.

### EXP-019: Fixes for the pilot-run-3 defects (vatdisc 0.1.3, nb02-rev5) · 2026-11-23 · TL workspace · ✅ (unit tests + SIMULATED web)
- **Defect 1, investigation:**
  - **Companies House format:**
    - *Prefix meanings:* Companies House, *Uniform Resource Identifiers (URI) Customer Guide*, v1.1 (05/12), prefix table p. 7 (NI = Northern Ireland company post partition, R0 = pre partition, SC, SO, SL, NC, NL, OC, LP, FC), and p. 3 (prefixes in upper case).
    - *Length:* **the guide does not state the 8-character rule.** It is stated on HMRC GOV.UK service pages ("8 numbers or 2 letters and 6 numbers").
    - *Empirical:* all **5,711,779** numbers in the 2026-11-01 snapshot have 8 characters; all NI numbers are `NI` + 6 digits; 5,125,251 numbers are 8 digits; `NI702760` = MR FUDGESTO LTD, Belfast.
  - So `00702760` is the canonical form of a **different register entry** (England & Wales), not an alternative spelling of `NI702760`.
  - **Reproduced:** the current code gives exactly the reported signals when a site prints the digits alone (`702760`) or with a separator the pattern did not accept (`NI-702760`, `N.I. 702760`, `NI: 702760`). The site text itself was not stored, so which form the site used is **not known**.
  - **Related defects found while testing:** `NI 702760` (with a space) was not recognised as the target number. For an England & Wales target `00702760`, the leniency for missing leading zeros also matched the digits inside `NI702760`, a false number hit.
- **Defect 1, fix (D-023):**
  - Prefixed numbers are recognised with separators and compared exactly in canonical form.
  - Digits printed without a prefix are **never zero-padded** for a prefixed target, and **never count as a number match** (D-025). If they equal the target's digits and the page states the matching jurisdiction within 150 characters ("Northern Ireland" for NI/NC/NL/R0, "Scotland" for SC/SO/SL), the result is `INFERRED_JURISDICTION_CONTEXT`: it can lift a name match to **MEDIUM, never STRONG**; without the name it is WEAK. Without a jurisdiction statement, the result is `PREFIX_OMITTED_UNCONFIRMED`: neither evidence nor conflict.
  - Different digits or a different prefix remain a **conflict**.
  - For England & Wales targets, digits that directly follow a register prefix are ignored.
  - New signals recorded: `number_match` and `company_numbers_seen` (raw forms, for audit).
- **Defect 2, fix (D-024):** `attempts_frame()` and `candidates_frame()` build tables with fixed column lists. An empty table is written with its header row, and unknown extra fields are kept, not dropped. Notebook 02 rev5 uses them.
- **Tests:** **141/141 pass** (33 new):
  - NI forms printed with the prefix → EXACT/STRONG.
  - Bare digits + "Northern Ireland" → **MEDIUM**, `INFERRED_JURISDICTION_CONTEXT`, never STRONG; inferred without the name → WEAK; bare digits alone → no number match, no conflict; wrong jurisdiction → not inferred.
  - `NI702761`, bare `702761` and `SC702760` → conflict.
  - E&W target vs `NI702760` on the page → conflict.
  - Scotland: bare digits + "Scotland" → MEDIUM (inferred); `SC 123456` printed → STRONG; not inferred from "Northern Ireland". LLP digits are never inferred.
  - E&W with and without leading zeros → STRONG.
  - Zero-candidate CSV readable with pandas, with all 16 headers; the old 1-byte behaviour is documented in a test.
  - One existing test expectation changed: found digits are now reported as printed (`1234567`, not `01234567`).
- **Simulated notebook run (rev5):** a zero-candidate pilot wrote a 165-byte `vat_candidates.csv` that pandas reads as 0 rows × 16 columns. The candidate, resume, guard and full-mode scenarios behaved as before. **Simulated; not discovery evidence.**
- **Limitations of the rule:**
  - The jurisdiction check is a text-proximity heuristic, and a page could mention "Northern Ireland" near the number for another reason. That is why it is capped at MEDIUM (D-025).
  - Digits printed without a prefix for OC/LP/FC targets can never be confirmed, because they are indistinguishable from an 8-digit England & Wales number.
  - `R0` numbers printed as `R` + digits are not recognised.
  - Re-grading run 3 needs a re-run, because page text is not stored.

### EXP-020: Pilot run 4, Notebook 02 rev5 in Colab · 2026-11-23 · Colab (Veronica) · ✅ COMPLETED (live) · `run_20261123T183608Z` · **authoritative pilot**
- **Run:** vatdisc **0.1.3**, nb02-**rev5**, `MODE="pilot"`, the same 20 pilot companies (D-013). Sample fingerprint `b9306ff540e47e41eb24cb196429c2c23d9f8237e219739e9fa47637fd065906` (matches EXP-004). The run folder and its files are **preserved unchanged**.
- **Source of the figures:** reported by Veronica from the run manifest and notebook outputs. **The TL has not inspected the run files.** The figures are internally consistent: outcomes and evidence levels each sum to 20, and the outcome and evidence counts agree.

| Measure | Value |
|---|---|
| Companies processed | **20** |
| Domain attempts | **185** |
| Resolved domains | **13** |
| Outcomes | **10 × `NO_DOMAIN_RESOLVED`**, **5 × `NO_ASSOCIATED_SITE_FOUND`**, **3 × `BLOCKED_BY_ROBOTS`**, **2 × `ASSOCIATED_SITE_NO_VAT_FOUND`** |
| Company-domain association evidence | **NONE 15 · WEAK 3 · MEDIUM 0 · STRONG 2** |
| VAT candidates | **0** |
| Company-level exceptions (`PIPELINE_ERROR`) | **0** |
| Companies with fetch errors | **5** (fetch-level errors recorded per domain, e.g. HTTP status or connection failure; not code exceptions) |
| Pages blocked by robots.txt | **4** |
| Wikidata entries for the sample | **0**: the query **completed without a reported error** (manifest: `entries=0`, `with_website=0`, `error=""`, checked by Veronica) and returned zero entries for the 400 sample companies |

- **What this run shows, kept separate by stage:**
  - **Discovery:** candidate domains were generated and checked for all 20 companies (185 attempts, 13 resolved); **no VAT-number candidate was found** on any fetched page.
  - **Company-domain association** (evidence that a site refers to the company, not proof of ownership; D-017): **2 companies STRONG**, MR FUDGESTO LTD and CLASSIC COMIC STORE LIMITED. Both have outcome `ASSOCIATED_SITE_NO_VAT_FOUND`: associated website found, no VAT number on the fetched pages.
  - **VAT verification:** **none performed, because there was nothing to verify.** Zero VAT candidates means no VAT number was available for the manual HMRC (GOV.UK) check. **No VAT number has been verified in this project.**
- **Key finding, the 0.1.3 correction on a live site:** MR FUDGESTO LTD (`NI702760`), on `mrfudgesto.co.uk`, now has an **exact Northern Ireland company-number match** and **STRONG** association evidence. The site returned HTTP 200, and the company number, company name and registered postcode signals all matched. In run 3 (0.1.2) the same company was graded **WEAK**, because the number was mis-normalised to `00702760` and treated as a conflicting company (EXP-018). This change is attributable to the D-023 correction, because the signals show the number now matching exactly. It is a single-company demonstration, not a performance measurement.
- **CLASSIC COMIC STORE LIMITED** also has STRONG association evidence. This is consistent with Veronica's manual corroboration in EXP-015 (the contact page shows the registered number and registered office).
- **robots.txt:** 3 companies ended `BLOCKED_BY_ROBOTS` and 4 pages were blocked under the RFC 9309 policy (D-020). For these companies fetching was **deliberately skipped**; they are not "nothing found".
- **Descriptive comparison of pilot runs (same 20 companies):**

| Run | Code | Domain attempts | Resolved domains | STRONG associations | VAT candidates |
|---|---|---|---|---|---|
| Run 2 (EXP-015) | 0.1.1 / rev2 | 193 | 14 | not reported | 0 |
| Run 3 (EXP-018), `run_20261123T174111Z` | 0.1.2 / rev4 | 193 | 14 | 1 | 0 |
| **Run 4 (EXP-020), `run_20261123T183608Z`** | **0.1.3 / rev5** | **185** | **13** | **2** | **0** |

  This comparison is **descriptive only and does not show an overall performance improvement**:
  - The extra STRONG association is MR FUDGESTO LTD, explained by the D-023 fix.
  - The lower attempt and resolution counts (−8 attempts, −1 resolved domain) are **not explained**. *(Explained later the same day; see the EXP-020 addendum below. The original wording is kept.)* They may reflect DNS or website changes between runs, network conditions, or the per-company stop rule. The TL has not compared the per-domain files.
  - Twenty companies, run a few hours apart, cannot separate code effects from changes on the web.
- **Interpretation: a descriptive, exploratory pilot result, not a population estimate.**
  - **0 of 20** pilot companies yielded a VAT candidate (0 of 5 in each stratum).
  - **No confidence interval and no population estimate are reported**, for the reasons given in EXP-015 (5 per stratum, equal allocation, unweighted).
  - **Precision, recall and false-positive rate were not measured.** With zero candidates, there was nothing to verify or match, and the project has no ground truth for recall.
- **Next:** the full 400-company run (EXP-022; renumbered from EXP-021 on 2026-11-23 because EXP-021 is now the exploratory manual review) needs Veronica's explicit go-ahead (D-022). It is the run designed for weighted, population-level estimates (docs/05 §6).

#### EXP-020 addendum: run 3 vs run 4 reconciliation and run-4 runtime · 2026-11-23 · Colab outputs (checked by Veronica) · ✅ explained
*Analysis of existing outputs only. No new run took place, and no file in either run folder was changed.*

**Observed: confirmed by Veronica directly from the run CSVs and the manifest**

| Item | Run 3 (`run_20261123T174111Z`, 0.1.2) | Run 4 (`run_20261123T183608Z`, 0.1.3) |
|---|---|---|
| Domain attempts | 193 | 185 |
| Companies whose attempt count differs | only **UK0204, MR FUDGESTO LTD** | |
| UK0204 attempts | **9** | **1** |
| UK0204 grade on its first domain, `mrfudgesto.co.uk` | not STRONG (the company-number defect, EXP-018) | **STRONG** (after the D-023 Northern Ireland number fix) |
| `mrfudgesto.com` (one of the 8 extra run-3 attempts) | **resolved, but not fetched: robots.txt unreachable** (D-020) | not attempted |
| CLASSIC COMIC STORE LIMITED (UK0205) STRONG domain | same domain in both runs | same domain in both runs |
| Wikidata-sourced attempts | 0 | 0 |

**What caused the difference: the code, through the existing stop rule**
- `discover_company` stops trying a company's remaining domain guesses once one domain reaches STRONG. This rule (D-014) is unchanged between 0.1.2 and 0.1.3; the TL compared the two packages function by function.
- The functions that generate, resolve and fetch domains are also identical. Only association grading changed (D-023, D-025).
- In run 4, `mrfudgesto.co.uk` (the 1st of 9 guesses) reached STRONG, so the other 8 guesses were never attempted. In run 3, the defect kept it below STRONG, so all 9 were attempted.
- The −1 resolved domain is `mrfudgesto.com`, which resolved in run 3 and was not attempted in run 4.
- **No difference attributable to execution conditions (DNS or website changes) was found.** This replaces the statement above that the lower counts are "not explained".

**What this means**
- 8 fewer attempts is the **expected effect** of the D-023 fix combined with the stop rule. It is **not a defect**, and it is **not a performance improvement** in itself.
- "Domain attempts" depends on association grading, so it is **not a stable measure of effort across code versions**. For cost and effort figures (Part 3), use *domains generated* and *pages fetched* per company, or state this caveat.

**Run-4 timing, observed from its manifest**

| Measure | Value |
|---|---|
| Companies processed | 20 |
| Wall-clock time (`sessions[].wall_seconds`) | **14 s** |
| Total company processing time (`total_company_seconds`, the sum over companies) | **53.9 s** |
| `MAX_WORKERS` | **6** |

`wall_seconds` is timed around the company-processing loop only. Notebook setup, the test gate, the Wikidata query and the HMRC probe (E0) are not included.

**Arithmetic on the observed values (derived, not separately measured):**
- mean 2.7 s per company;
- 53.9 ÷ 14 ≈ 3.9 companies processed in parallel on average, against 6 workers.

**Extrapolation to 400 companies: an ESTIMATE, not a measurement and not a guarantee**
- **Indicative wall time: 14 s × 20 = 280 s ≈ 4 min 40 s.** Scaling by 20 is defensible because the pilot and the full sample have the same equal allocation, 5 vs 100 companies per stratum.
  - Cross-check: 53.9 s × 20 ÷ 6 workers ≈ 180 s. This assumes all 6 workers are always busy, which the pilot did not achieve, so the larger figure is used.
- **Planning estimate with a 50% allowance: about 7 minutes** (280 s × 1.5 = 420 s).
- **Why it is uncertain:**
  - 20 companies are too few to show how slow hosts and 10-second timeouts are spread across companies;
  - network conditions differ between Colab sessions;
  - setup steps are excluded;
  - time grows if more sites resolve or if candidates trigger fetches of more pages.

**Test evidence before run 4:** the Colab output supplied by Veronica showed **141 passed in 3.05 s** before run 4 started. No tests were run during this reconciliation.

**Not established:** nothing material. The outcome classification of UK0204 in run 3 was not part of this check, and the run-3 totals for robots.txt are still not transcribed (EXP-018).

### EXP-021: Exploratory manual review of 3 pilot companies (post hoc) · 2026-11-23 · Manual browser review (Veronica) · 🟡 PARTIAL: CLOSED WITH REDUCED SCOPE (D-026) · **not a completed E13 audit**
- **What it is:** Veronica investigated 3 of the 20 pilot companies by hand in an ordinary browser. This replaces the planned E13 audit (D-009; protocol in `docs/e13_manual_audit_protocol.md`, kept unchanged) with a much smaller scope. Veronica reduced the scope to avoid disproportionate manual effort (D-026).
- **Scope:**
  - **Reviewed:** UK0001, UK0002, UK0003. These are 3 of the 20 pilot companies, and all three are in stratum S1 (no accounts filed yet).
  - **NOT MANUALLY AUDITED:** the other 17 pilot companies (UK0004–UK0005, UK0101–UK0105, UK0201–UK0205, UK0301–UK0305), and the 10 further E13 companies outside the pilot (UK0006–UK0007, UK0106–UK0107, UK0206–UK0208, UK0306–UK0308).
- **How it differs from the protocol:**
  - **Post hoc, not blind.** The review took place after the pipeline results for these companies had been seen. Protocol step 1 required the reverse order.
  - **Not randomised and not representative.** The three are the first three companies in sample order. Stopping after three was not part of the protocol, so they are not a random or representative subset of the pilot, the sample or the frame.
  - **Not recorded:** the search queries, the number of results reviewed and the time spent per company were not supplied to the TL.
- **Four questions, answered separately for each company:**
  - *Website discovery:* was a website found?
  - *Business association:* does the website refer to a business with this name?
  - *Legal-entity association:* is there evidence that the website belongs to **this registered company**, identified by its company number?
  - *VAT:* no VAT number was found for any of the three companies, so nothing was verified.

**UK0001: RICHEN GROUP LTD** (company number 17524390 · Huntingdon · SIC 41201 · incorporated 15/10/2026)
- **Website examined:** https://www.richengroup.com/
- **Finding (Veronica):**
  - The site belongs to an international business that uses the Richen name.
  - No evidence was found linking it to the sampled UK company.
  - Other, different businesses with the same or similar names were found. Their names and URLs were not recorded.
- **Business association:** a name match only.
- **Legal-entity association with 17524390:** **not established.**
- **Classification:** **NAME_COLLISION**; association with the UK company unconfirmed.
- **Pipeline grade:** **WEAK**, as reported by Veronica. That remains appropriate, because a name-only match is WEAK under D-017. The TL has not checked in the run-4 files which domain the WEAK grade was attached to.
- **VAT:** none found, none verified.
- **Unresolved:** whether 17524390 has a website at all. Not finding one does not show that none exists.

**UK0002: HOT YOGA HEAVEN LTD** (company number 17222911 · Hebburn · SIC 93130 Fitness facilities · incorporated 15/05/2026)
- **Website examined:** https://www.hotyogaheaven.co.uk/
- **Finding (Veronica):** the site's terms identify the operator as Hot Yoga Heaven Ltd, **company number 15550936**. This is a different company number from the sampled 17222911.
- **Reported, not verified:** Veronica reported that company 15550936 was dissolved in August 2025. The source of this was not recorded, and the TL has not verified it.
- **TL check against the sampling snapshot** (Companies House, 2026-11-01; it lists live companies only):
  - 15550936 is **not** in the snapshot. That is consistent with it not being live on that date. It does not prove dissolution or the date, because the snapshot contains no dissolved companies.
  - 17222911 is Active. It is the only live company in the snapshot whose name contains "HOT YOGA HEAVEN".
- **Interpretation:** the same business may have continued under a newly incorporated company, for example after a reincorporation, with the website's terms still naming the older company. **Not established:** legal succession, or any legal link between the two companies. On the register they are two separate companies.
- **Business association:** the business name on the site matches the sampled company's name.
- **Legal-entity association with 17222911:** **not established.** The site names a different company number.
- **Pipeline grade:** **WEAK**, as reported by Veronica. That remains appropriate because of the conflicting company number: under D-017, a name match plus a different company number is WEAK. The manual review gives no grounds to upgrade it.
- **VAT:** none found, none verified.
- **Unresolved:**
  - Who operates the site now.
  - Whether its terms are out of date.
  - The status and dissolution date of 15550936. These could be checked by hand on the Companies House service at £0; that has not been done.

**UK0003: HYPE INTERNATIONAL SOUND LTD** (company number 17084684 · Bristol · SIC 96090 · incorporated 11/03/2026)
- **Finding (Veronica):**
  - Social media pages were found.
  - **No company website** was identified.
  - Following the protocol's privacy rule, the social media URLs were **not recorded**, and none are given here.
- **Legal-entity association:** the social media pages are **not established** as belonging to the company.
- **Classification:** **SOCIAL_MEDIA_ONLY / WEBSITE_NOT_FOUND**; legal-entity association unconfirmed.
- **Pipeline:** the review did not state this company's pipeline outcome, so none is recorded here.
- **VAT:** none found, none verified.

- **What this review can and cannot support:**
  - **It can** illustrate three ways website-based discovery fails, as qualitative examples: a name collision with an unrelated business; a website whose legal page names a different (possibly earlier) company; and a business with social media but no website.
  - **It cannot** support recall, false-negative rate, precision or coverage figures. Three post-hoc, non-random cases are not a basis for any rate.
  - **It is not combined** with the EXP-020 automated results. No EXP-020 figure, outcome or grade has changed.
  - It must always be reported as "in 3 manually reviewed pilot companies…", never as a percentage of the pilot or the sample.
- **VAT status of the project:** this review found no VAT number. **No VAT number has been verified in this project.**
- **Audit record:** `data/manual_audit/e13_exploratory_review_2026-11-23.csv`, a new file containing only these 3 cases.
- **The original E13 sheet, `data/results/e13_manual_audit_sheet.csv`:**
  - The TL's local copy is **0 bytes**. On 2026-11-20 the TL caused this when it rewrote the file during the D-017 column rename: the file was opened for writing before it had been read, which emptied it. This had not been recorded before.
  - The file was **not modified, regenerated or deleted** now.
  - **Veronica's Drive copy has not been inspected by the TL.** It should be checked before the repository is published.
- **TL notes (analysis, not findings):**
  - Website-based discovery cannot reach a business whose only online presence is social media. Collecting from social media platforms is out of scope (platform terms, personal data; D-010).
  - In a production system, a conflicting company number on a site could be checked against the register, including dissolved companies, to separate an unrelated company from a possible predecessor. This needs a dataset that includes dissolved companies; the snapshot used here does not. **Proposal only; not implemented.**

### EXP-022: Full 400-company run, Notebook 02 rev5 in Colab · 2026-11-23 · Colab (Veronica) · ~~✅ COMPLETED (live)~~ 🟡 **PROCESSING COMPLETE (400/400 checkpointed) · NOT FINALISED** (corrected 2026-11-24) · `run_20261123T215449Z`

> **Correction 2026-11-24, from Veronica's direct inspection of the run folders in Google Drive.** This takes precedence over anything below that conflicts with it. The original text below is kept, with corrected passages struck through.
> - **Processing complete; NOT finalised.**
>   - All **400** companies were processed and written to `checkpoint_companies.jsonl`.
>   - Notebook 02's results step did **not** complete. That step writes the result CSVs and then marks the run `complete`.
> - **Files present** in `run_20261123T215449Z`: `checkpoint_companies.jsonl`, `run_manifest.json`, `wikidata_websites.csv`.
> - **Absent:** `company_outcomes.csv`, `domain_attempts.csv`, `vat_candidates.csv`, `pipeline_errors.csv`. Also absent, because a later cell writes it: `hmrc_manual_checks_full.csv`.
> - **Manifest:**
>   - `mode` = `full`; vatdisc `0.1.3`; `config.MAX_WORKERS` = 6;
>   - `sessions[0].wall_seconds` = **284**: the processing-loop (session) wall time;
>   - `sessions[0].finished_utc` = 2026-11-23T22:00:16Z;
>   - `status` = `running`; the top-level `finished_utc` and `total_company_seconds` are null or missing.
> - **The finalisation failure is unexplained.** Why the results step stopped is not recorded. From the code: that cell writes the four CSVs **before** it sets `complete`. All four being absent means it either did not run or stopped before its first write.
> - **Figures in this entry:** they cannot have come from the final CSVs, which do not exist. **Their derivation from the run's records has not been documented** (unresolved).
> - **Failed attempt identified: `run_20261123T213533Z`.**
>   - mode `full`; vatdisc 0.1.3; `MAX_WORKERS` 6; status `running`;
>   - files present: `checkpoint_companies.jsonl`, `run_manifest.json`, `wikidata_websites.csv`.
>   - **Excluded:** `protego` was missing and fetch operations failed. It is never combined with the valid run.
> - **Neither folder has been edited.** Finalising or resuming either one in the notebook would write files into it and append a session (from the code). Do not do this without Veronica's decision.
> - **Unresolved execution-control question (failed attempt).** From the code, a missing `protego` should make the robots tests skip. The exact-count test check (141) should then stop the notebook *before* a run folder is created. Yet `run_20261123T213533Z` has a run folder and a checkpoint. How the attempt reached the processing step is **not recorded**. This is an open question about how the notebook was executed. It is **not** an established bypass of the safety checks.
> - **Result tables: read-only reconstruction chosen (D-029, option b).** Script: `scripts/reconstruct_exp022.py` (sha256 `c1e448b5…966e`).
>   - **Method:** the notebook's own results-step logic (rev5 cell 18), using the original vatdisc 0.1.3 functions, applied to `checkpoint_companies.jsonl`. The last record per company wins. Outcomes are those stored at run time; `classify_outcome` is re-applied only as a cross-check.
>   - **Output:** `data/derived/exp022_reconstruction/`, never the run folder.
>   - **Validated on a simulated full run only:** the four reconstructed CSVs were byte-identical to that notebook's own CSVs. This was also true from a checkpoint-only, read-only folder copy.
>   - ~~**Status 2026-11-24:** **not yet run on the real EXP-022 checkpoint**, so no reconstructed EXP-022 figure exists yet. Reconciliation against the figures reported above is pending.~~ *(superseded by the update below)*
> - **Update 2026-11-24 (~18:45):** Veronica reports that the reconstruction ran successfully on the real checkpoint, with **46 candidate rows**. The TL has **not yet seen** `reconciliation.csv` or `candidate_completeness.csv`, so whether every reported figure reconciles (MATCH) is **not yet confirmed**.
> - **HMRC verification preparation:** `scripts/build_hmrc_register.py` (sha256 `395704e3…9905`) builds `data/verification/exp022_hmrc_manual_checks.csv` from the derived files. That register has one row per distinct VAT number, linked to its target company, with everything that existing evidence establishes filled in. Its `score` mode compares the HMRC name and postcode with Companies House once the checks are entered, and proposes classes under the draft rules (docs/12 §2 V3), pending D-027 *(D-027 since decided; rule application confirmed for all nine records, see EXP-023)*. Tested on a synthetic fixture only. **The register has not yet been built from the real derived files**, which are on Drive. **No HMRC check has been made.**
- **Source of the figures:** ~~verified and reported by Veronica from the run's outputs and manifest~~ checked and reported by Veronica from the run's records; this is not HMRC verification. *(Corrected 2026-11-24 from Veronica's Drive inspection.)* The final result CSVs do not exist, and the derivation of the figures is not documented. **The TL has not inspected the run files.** The run folder and manifest are **preserved unchanged** ~~and CSVs~~. *(Corrected 2026-11-24 from Veronica's Drive inspection.)* There are no final CSVs.
- **Checks on the reported figures:**
  - The outcome counts sum to 400.
  - The stratum candidate counts sum to the 9 candidate-bearing companies.
  - The TL re-computed the weighted estimate below with the project's own estimator, `vatdisc.estimate.stratified_proportion`, using only the reported stratum counts.

**Run details (observed)**

| Item | Value |
|---|---|
| Run ID | `run_20261123T215449Z` |
| Notebook | `02_discovery_pipeline_013_rev5.ipynb`, as named in Veronica's Colab. The TL has not compared this copy with `notebooks/02_discovery_pipeline.ipynb`; the notebook's own version, test-count and fingerprint checks apply in either case. |
| Library version | vatdisc **0.1.3** |
| Mode | `full` (manifest; confirmed 2026-11-24). The notebook cannot run full mode unless `CONFIRM_FULL_RUN = True` (D-022). |
| `MAX_WORKERS` | 6 (manifest `config`; confirmed 2026-11-24) |
| Companies processed | **400 / 400 processed and checkpointed** (100 per stratum; sample fingerprint check in the notebook). **Run not finalised** (see the correction above). |
| Automated tests before the run | **141 passed** (Colab, reported by Veronica) |
| Company-level errors (`PIPELINE_ERROR`) | **0** |
| Session wall time, processing loop (`sessions[0].wall_seconds`) | **284 s** (confirmed 2026-11-24; session finished 2026-11-23T22:00:16Z) |

**Session wall time against the pre-run estimate:** the EXP-020 addendum estimated about 280 s, with about 420 s as a planning figure. The processing loop took 284 s. That is the same measure as the estimate's basis, `sessions[].wall_seconds` (confirmed 2026-11-24). One run does not validate the method in general.

**Earlier attempt (failed, excluded)**
- An earlier attempt at the full run **failed because the `protego` dependency was missing** in the Colab runtime, and fetch operations failed.
- It is an **execution failure** and is **excluded from every result**. No figure from it is used.
- ~~Its run ID, and whether it left a run folder, were not supplied to the TL and are not recorded here.~~ *(Corrected 2026-11-24 from Veronica's Drive inspection.)* The attempt is `run_20261123T213533Z` (mode `full`, vatdisc 0.1.3, `MAX_WORKERS` 6, status `running`), with a checkpoint, manifest and Wikidata CSV. Anything it left is preserved, not deleted.

**Metadata inconsistency in the run record (preserved, not corrected)**
- The manifest's `status` reads **`running`**, even though all 400 companies were processed and a finish timestamp is recorded. *(Corrected 2026-11-24 from Veronica's Drive inspection.)* The recorded finish time is the session's (`sessions[0].finished_utc` = 2026-11-23T22:00:16Z). The top-level `finished_utc` and `total_company_seconds` are missing.
- **The run record has not been edited.** ~~This log entry is the correction on record: the run is treated as complete on the evidence of 400/400 processed companies and the written outputs.~~ *(Corrected 2026-11-24 from Veronica's Drive inspection.)* The run is **not** treated as complete. Processing of all 400 companies is complete and checkpointed. Finalisation is not: the final CSVs were never written.
- **How the notebook sets these fields (from the code):**
  - The processing cell writes each session's `finished_utc` and saves the manifest.
  - A later cell writes the result CSVs and **then** sets `status: "complete"` together with a top-level `finished_utc`.
  - ~~Which of the two timestamps is present was not specified, so~~ *(Corrected 2026-11-24 from Veronica's Drive inspection.)* Only the session timestamp is present, so the results cell did not complete. **Why it did not complete is not established.**
- **Practical consequence (from the code):** the resume guard refuses only runs marked `complete`. **Do not resume this run or re-run any notebook cell against this folder**, because that could append a session and rewrite its outputs.

**Outcomes (unweighted, 400 companies)**

| Outcome | Companies |
|---|---|
| `NO_DOMAIN_RESOLVED` | 171 |
| `NO_ASSOCIATED_SITE_FOUND` | 136 |
| `BLOCKED_BY_ROBOTS` (fetching was deliberately skipped, D-020) | 54 |
| `ASSOCIATED_SITE_NO_VAT_FOUND` | 30 |
| `VAT_CANDIDATE_ON_ASSOCIATED_SITE` | 6 |
| `VAT_CANDIDATE_ON_WEAK_SITE` | 3 |
| **Total** | **400** |

"No VAT number found" never means "not VAT registered". For the 54 robots-blocked companies, nothing was fetched at all.

**Candidates, kept separate by stage**
- **Discovery:**
  - **9 companies** carry at least one VAT candidate, with **9 distinct VAT numbers** and **10 unique company / domain / VAT combinations**. The mapping behind the extra combination is not recorded here.
  - By the code's definitions (`classify_outcome`), each of these 9 companies has at least one candidate that **passes the VAT checksum**. A valid checksum is a filter, not verification (EXP-005).
- **Company-domain association** (evidence, not proof of ownership; D-017):
  - **6 companies** have a candidate on an **associated** site: **5 STRONG, 1 MEDIUM**.
  - **3 companies** have candidates only on sites with **NONE** association evidence (`VAT_CANDIDATE_ON_WEAK_SITE`). These numbers may belong to an unrelated business and **must not be treated as matches**.
- **VAT verification:** **none has been HMRC-confirmed.** Manual GOV.UK checks have not yet been carried out (D-003). *(Update 2026-11-24: carried out in EXP-023; 9/9 VALID.)*
- **Entity resolution** (does the number belong to *this* company?): **not yet done.** *(Update 2026-11-24: done in EXP-023; 2 MATCH, 4 AMBIGUOUS, 3 MISMATCH.)*

**Candidate-bearing companies by stratum (unweighted)**

| Stratum | Companies with a candidate | n |
|---|---|---|
| S1_no_accounts_yet | 2 | 100 |
| S2_micro | 1 | 100 |
| S3_small | 2 | 100 |
| S4_larger_or_subsidiary | 4 | 100 |
| **Total (unweighted)** | **9** (2.25%) | 400 |

**Weighted estimate (covered frame; method in docs/05 §6)**
- **What is estimated:** the **candidate discovery yield**, meaning the share of companies in the covered frame for which this £0 pipeline finds at least one checksum-valid VAT candidate, on any site.
- **Stratum sizes N_h:** S1 1,129,631 · S2 1,591,862 · S3 1,358,986 · S4 131,281. Covered frame N_c = 4,211,760.
- **Point estimate: ≈ 1.684%.**
- **Approximate 95% CI: 0.31% – 3.06%.** This is the stratified variance with a normal approximation (SE ≈ 0.70 pp). With only 9 companies carrying a candidate, the interval is rough.
- **The 779 `OTHER` companies** (D-011) were not sampled and remain a stated coverage limitation. Applying the bounds in docs/05 §4 gives a full-frame yield between about 1.684% and 1.703% (derived arithmetic).
- **This is not a coverage figure for correct VAT numbers.** It counts the 3 NONE-association companies, and no candidate has been verified or matched. A yield of verified and correctly matched VAT numbers would be lower or equal; it is **unknown until verification and matching are done**.

**What can and cannot be claimed**
- **Can:** the outcome distribution and candidate counts for these 400 companies; the weighted candidate discovery yield with its interval; the runtime.
- **Cannot:**
  - any HMRC-verified VAT number *(true when this entry was written; see EXP-023)*;
  - any precision, recall or false-positive rate. None has been measured: there has been no verification and no matching, and there is no ground truth for recall;
  - any statement about the wider supplier population (sole traders, partnerships; docs/05 §1).
- **The 20 pilot companies** are included in this run. Their EXP-022 results are separate from EXP-020 and change nothing in it. Differences between the two runs for these companies have not been analysed.

**Next (not started):**
1. Manual GOV.UK checks of the checksum-valid candidates, STRONG first (D-003, J1). Never automated.
   - Notebook 02 writes `hmrc_manual_checks_full.csv` when checksum-valid candidates exist (from the code), in a cell after the results step. *(Corrected 2026-11-24 from Veronica's Drive inspection.)* It is **absent**: the candidates exist only in the checkpoint records.
2. Entity matching of HMRC-registered name and postcode against Companies House.
3. Only then can a false-positive audit (E10) or precision on such a small number of candidates be considered. With 9 companies, any interval will be very wide.
4. Privacy review (D-010) before anything from this run is published.

### EXP-023: Manual HMRC verification and entity attribution of the EXP-022 candidates · 2026-11-24 · Manual GOV.UK checks (Veronica) · ✅ COMPLETED
- **Input:** the **9 distinct candidate VAT numbers** from EXP-022. They come from its read-only reconstruction from the real checkpoint (D-029), where Veronica reports 46 candidate rows reduced to 9 distinct numbers.
  - EXP-022 itself was processed and checkpointed but **never finalised**: its manifest still reads `running`, and its own final CSVs are absent (see EXP-022).
- **Method:**
  - All 9 numbers were checked **manually** on the official GOV.UK "Check a UK VAT number" service on **24 November 2026**: one lookup per number, no automation (D-003).
  - Results were entered in the register.
  - Each number was then classified for entity attribution under **D-027**.
- **Files:**
  - `data/verification/exp022_hmrc_manual_checks.csv` (the register, updated after the checks);
  - `data/verification/exp022_hmrc_manual_checks_before_hmrc_update.csv` (pre-update backup, **preserved**);
  - `data/verification/exp022_hmrc_checklist.md`.

  The TL has **not inspected** these files. All figures below are as reported by Veronica.
- **Spend:** £0. The GOV.UK checker is free. This is the actual PoC spend and is kept separate from any production cost estimate (D-002).

**Two separate questions, two separate answers**
1. **HMRC validity.** Is each number a registered UK VAT number? **9 of 9 VALID.**
2. **Entity attribution (D-027).** Does the HMRC registration belong to the **target Companies House company**? The rule compares the normalised registered name and the normalised postcode with Companies House:
   - **MATCH:** both agree;
   - **AMBIGUOUS:** exactly one agrees;
   - **MISMATCH:** neither agrees.

| Website evidence (verification tier) | MATCH | AMBIGUOUS | MISMATCH | Total |
|---|---:|---:|---:|---:|
| STRONG (T1_strong_association) | 2 | 3 | 0 | 5 |
| MEDIUM (T2) | 0 | 0 | 1 | 1 |
| NONE (T3) | 0 | 1 | 2 | 3 |
| **Total** | **2** | **4** | **3** | **9** |

**Observed proportions in this manually verified candidate set** (unit: distinct VAT number, n = 9, all HMRC-valid):

| Measure | Value | What it is | What it is not |
|---|---|---|---|
| Strict confirmed entity match | **2 / 9 (22.2%)** | Name **and** postcode agree with the target company | Not precision; not a population rate |
| Observed mismatch | **3 / 9 (33.3%)** | Neither name nor postcode agrees | **Not a population-wide false-positive rate** |
| Ambiguous (unresolved) | **4 / 9 (44.4%)** | Exactly one of the two agrees | **Neither counted as correct nor as a false positive** |

**Interpretation (descriptive only)**
- **HMRC validity does not establish attribution.** Every candidate number is a real VAT registration, but only 2 of 9 strictly belong to the target company. A checksum-valid, HMRC-valid number found on a website can still belong to someone else.
- **By website evidence:**
  - **STRONG (n = 5):** 2 MATCH, 3 AMBIGUOUS, 0 MISMATCH.
  - **MEDIUM (n = 1):** 1 MISMATCH.
  - **NONE (n = 3):** 1 AMBIGUOUS, 2 MISMATCH.

  The pattern is in the direction the association gate was designed for: no mismatch among the 5 STRONG cases, and 2 of 3 NONE cases mismatched. With n = 5, 1 and 3 this is **descriptive only**; **no statistically reliable error rate** is claimed for any tier.
- **Possible explanations, not investigated case by case.** An `AMBIGUOUS` or `MISMATCH` result may reflect:
  - a different business;
  - an HMRC address that is a principal place of business rather than the registered office;
  - a trading name;
  - a VAT group registered under a representative member.

  D-027 has no separate VAT-group class, so such cases fall into `AMBIGUOUS` or `MISMATCH`.

**Rule-application check: ~~pending~~ RESOLVED (2026-11-24).** `scripts/build_hmrc_register.py score` labels two edge cases `AMBIGUOUS` where the D-027 rule would not:
- a **different name** with a postcode in the **same district only** (`SAME_DISTRICT`), which the rule calls `MISMATCH`;
- any comparison where the HMRC name or postcode is **missing**.

~~Whether the 4 `AMBIGUOUS` rows were produced by that mode, and whether any of them is such a case, has not been confirmed to the TL. Until it is, the 4/3 split between `AMBIGUOUS` and `MISMATCH` is as reported.~~

**Resolution (Veronica, 2026-11-24).** She checked all 4 `AMBIGUOUS` rows against the D-027 rule:
- 3 rows: name agrees, postcode does not;
- 1 row: postcode agrees, name does not.

In each case exactly one attribute agrees, so the class is correct. **No row is `SAME_DISTRICT` or `MISSING`.**

In the register, the non-agreeing value is labelled `MISMATCH`, where the builder's `score` mode would say `DIFFERENT`; the meaning is the same. Veronica confirms the rule against **all nine records**. **The classification stands unchanged: 2 MATCH, 4 AMBIGUOUS, 3 MISMATCH.** The register was not modified. The TL has not inspected it; this resolution is as reported by Veronica.

**Not claimed:** precision, recall, false-negative rate, population prevalence, or a population-wide false-positive rate. There is **no independent ground truth** for the 391 companies where no candidate was discovered. The 9 candidates are every candidate the run found, not a random sample of companies.

**Still open:**
- ~~Rule application~~ resolved (see above).
- The TL has not reviewed the reconstruction's `reconciliation.csv` (EXP-022 / D-029).
- The 4 ambiguous cases are unresolved.
- The register has not had a privacy review (D-010, D-015).

### EXP-024: Germany website experiment: USt-IdNr. discovery on 10 large listed companies · documented 2026-11-24 · Colab (Veronica) · ✅ COMPLETED (small exploratory experiment)
- **Purpose:** test whether the UK website route can surface German VAT IDs (USt-IdNr.) from legal pages. It does this at very small scale, using the existing fetching code. This is **not** a coverage, compliance or accuracy estimate.
- **Sample:** a **10-company cross-sector convenience sample of large German listed companies**. The companies were **selected before** any VAT identifier was looked up. **Exploratory; not statistically representative.**
  - adidas AG, BASF SE, Commerzbank AG, E.ON SE, Fraport AG, Henkel AG & Co. KGaA, Infineon Technologies AG, Mercedes-Benz Group AG, SAP SE, Vonovia SE.
- **Method:**
  - **The UK pipeline was not modified.** The experiment reused the existing robots-aware `Fetcher` (D-020: robots and redirect checks retained) and the same-host `legal_links()`.
  - **Pages:** each homepage, plus up to five legal links on the same host.
  - **Requests:** sequential and low-volume, with a one-second per-host delay.
  - **Extraction:** Germany-specific identifier formats, distinguishing the **USt-IdNr.** (VAT ID) from the **W-IdNr.** (business ID; docs/09 G6).
  - **Not done during the experiment:** **no checksum, and no authoritative validation** (no BZSt, no VIES). *(Manual VIES checks followed on 2026-11-24; see below.)*
- **Source of the figures:** reported by Veronica from her Drive artefacts. **The TL has not inspected these files.**
- **Artefacts:** all kept unchanged.

| Artefact | Path | SHA256 |
|---|---|---|
| Initial adidas pilot (metadata `page_metadata.json`) | `data/raw/germany/EXP-024/adidas_pilot/` | — |
| BASF complete page evidence | `data/raw/germany/EXP-024/basf_se/` | — |
| Per-company page metadata | `data/raw/germany/EXP-024/<slug>/page_metadata.json` | — |
| Evidence JSON files | `data/derived/germany/EXP-024/` | — |
| Consolidated evidence | `exp024_consolidated_evidence.csv` | `771ab441efbab0dc8e9316987d913967b21990b9c5172e53a845cedc54a2ba00` |
| Company summary | `exp024_company_summary.csv` | `a63efe07c5b11087d95e7cc3328fc144f65ec011a0e50bdefdec9b0511ba205e` |
| Metadata reconciliation (page level) | `data/derived/germany/EXP-024/exp024_metadata_reconciliation.csv` | `806bc3de7f6d7ad25ada7d955275f084b27a1470413e0f11dfac50d3dd838fc4` |

**Results (as reported)**

| Measure | Value |
|---|---|
| Companies | **10** |
| Page attempts / successful page retrievals | **26 / 22** |
| Homepage HTTP 200 | **6**: BASF, Commerzbank, Fraport, Henkel, Infineon, Vonovia |
| Homepage HTTP 403 (access refused by the server) | **3**: adidas, E.ON, Mercedes-Benz |
| Not fetched: **robots rules disallow** (the project policy, D-020) | **1**: SAP |
| Distinct USt-IdNr. candidates detected | **2** |
| W-IdNr. detected | **0** |
| Sample discovery yield (companies with a candidate) | **2 / 10 (20%)**, **descriptive only** |

- ~~**Breakdown of the 4 unsuccessful page attempts:** this is **not reconciled here**. The company-level outcomes above are as reported; the per-attempt breakdown is in the metadata reconciliation file.~~ **Reconciled (2026-11-24, from the page-level metadata reconciliation file; reported by Veronica):**
  - 26 page attempts = 22 successful retrievals + 4 unsuccessful.
  - The 4 unsuccessful attempts are **3 HTTP 403 responses** (the homepages of adidas AG, E.ON SE and Mercedes-Benz Group AG) and **1 robots exclusion** (SAP SE).
  - For SAP, robots.txt **was fetched successfully** and its rules disallowed access. It was not an unreachable robots.txt.
  - The other 6 companies had HTTP 200 homepages.
  - *Derived:* since only these 4 attempts were unsuccessful, the 403 and robots companies had no further page attempts.
- **No final homepage outcome is reported as a network or module error.** The 6 + 3 + 1 outcomes account for all 10 companies.

**The two candidates (discovery; VIES validity checked afterwards, see below)**

| Company | Candidate | Label on the page | Page | Company context on the page |
|---|---|---|---|---|
| BASF SE | `[USt-IdNr. withheld]` | `Umsatzsteuer-Ident.-Nr` | Official legal credits page | BASF SE, Ludwigshafen, HRB 6000 |
| Fraport AG | `[USt-IdNr. withheld]` | `Umsatzsteuer-Identifikationsnummer` | Official Impressum page | Fraport AG, Frankfurt am Main, HRB 7042 |

- **Association evidence:** in both cases the label is explicit, and the same page names the target legal entity, its seat and a commercial-register (HRB) number. This is **website association evidence**, not official attribution.
  - The UK grader (D-017) was not applied.
  - The HRB numbers were **not** checked against the Handelsregister.
- ~~**Validity:** **not established.** No BZSt or VIES check and no checksum were performed. The two numbers have the `DE` + 9-digit form; nothing more is shown.~~ *(Superseded 2026-11-24: both are VALID in VIES; holder identity is not confirmed. See the VIES section below.)*

**Negative outcomes, kept separate (absence ≠ no VAT ID)**
- **Robots disallowance (1, SAP):** robots.txt was fetched and its rules disallowed access, so the page was not fetched. That is a policy outcome, not a finding about the site's content.
- **HTTP 403 (3, adidas, E.ON, Mercedes-Benz):** the server refused the homepage.
  - Inferred from the design, which takes legal links from the homepage: no legal pages were reached for these companies.
  - The 403s were **not** retried or circumvented (no proxies, no changed user agent).
- **Fetched, no USt-IdNr. detected (4, Commerzbank, Henkel, Infineon, Vonovia):** a USt-IdNr. may exist on pages outside the homepage and the five same-host legal links, or in a form the patterns did not match.
- **For all 8 companies without a candidate:** **zero detected identifiers is not evidence that the company has no USt-IdNr.**

**Limitations**
- **The sample:**
  - 10 large listed companies, chosen by convenience, not drawn from a frame. These are the companies most likely to keep a formal Impressum.
  - The **20% yield does not generalise** to German companies, to SMEs, or to the UK figure (1.684% weighted; EXP-022), which comes from a probability sample.
- **Not measured:** entity attribution (identity), precision, recall or false-positive rate. Validity was checked afterwards for the 2 candidates only (VIES, below).
- **W-IdNr. distinction not exercised live:** no W-IdNr. appeared, so the separation was never tested on a real one. *(Follow-up 2026-11-24: no verifiable genuine example could be found either; see the research note below.)*
- **Reproducibility limitation (added 2026-11-24):** **EXP-024's German identifier extraction implementation has not been preserved in the inspected repository artefacts.** The extraction was executed during the Colab experiment, but its original code has not been located in the saved notebook, package source, scripts or tests. The two observations remain supported by preserved source-page evidence and evidence records. ~~However, the extraction logic cannot currently be independently rerun or unit-tested.~~ This is a reproducibility limitation, not evidence that the observed identifiers are incorrect. *(Superseded in part: see the update of 2026-11-26 below.)*
  - *Investigation reported by Veronica:*
    - `notebooks/02_discovery_pipeline.ipynb` has 29 cells. Neither its source nor its saved outputs contain a German-specific extraction implementation or any EXP-024 evidence.
    - `notebooks/`, `scripts/`, `src/` and `tests/` contain none of `GERMAN_ID_PATTERN`, `LABEL_PATTERN`, `W_IDNR` or `UST_IDNR`.
    - `src/vatdisc/` contains the UK implementation only.
    - No German-specific unit tests were identified.
  - *TL check of its own workspace copy of the repository (not Veronica's Drive):* the same result. The notebook has 29 cells; there are no matches for these identifiers, or for "USt-IdNr", "W-IdNr" or "Umsatzsteuer", in those folders; and `src/vatdisc/` has no German module.
  - This does not establish that the original code never existed. No code has been reconstructed or presented as the original.
  - *Update 2026-11-24:* a ~~**independently written**~~ **separately implemented** reproduction test now reproduces both observations from the preserved HTML (see the follow-up section below). ~~**The original implementation is still not recovered.**~~
  - *Update 2026-11-26:* **plausible original extraction code has been recovered** in the current working Colab notebook `02_discovery_pipeline_013_rev5.ipynb` (Drive copy, inspected read-only; cells 86, 89, 105 and 107). The searches above covered the repository artefacts and the TL workspace, not this working notebook. It has **not** been verified that these cells are the exact notebook revision present when EXP-024 ran: Drive lists the notebook's revisions, but historical revision content could not be downloaded through the available connector.
    - **Scope of the recovery (added 2026-11-26).** The recovered cells (86, 89, 105 and 107) contain candidate-extraction logic: the German identifier regex, the identifier classification rule, page fetching, and the writing of **separate per-company identifier evidence files** (cell 89 writes `identifier_evidence.json` for the pilot company; cell 107 writes one `<slug>_identifier_evidence.json` per remaining company). These per-company files are **not** the consolidated evidence file. **None of the four recovered cells writes `exp024_consolidated_evidence.csv`.** In the current notebook, the code that writes that file is in a later cell, cell 110, which is a separate, later step. Cell 110, and cells 106, 109, 111 and 112, which name other EXP-024 outputs, have not been exported or reviewed and are not counted as recovered. The recovery therefore supports plausible original **candidate-extraction logic**, not recovery of the **complete original EXP-024 pipeline**.
    - **Cell timestamps (added 2026-11-26).** Colab's execution metadata records the last runs of cells 86, 89, 105 and 107 at 18:07:21, 18:16:52, 18:18:36 and 18:20:01 UTC on 24 November 2026, before the EXP-024 report at 20:23 Bucharest time (18:23 UTC). This is **consistent with** the reported chronology, but it does **not prove** that these exact cells, with this exact code, were used in the EXP-024 run. The metadata records when a cell was last run; it does not show whether the cell's code was edited afterwards. The notebook was last saved on 25 November 2026. Drive lists a revision saved at 18:20:12 UTC on 24 November, but its content could not be downloaded through the available connector, so it could not be compared.
- **Raw page evidence** (`data/raw/germany/…`) must not be published without the D-010 privacy and licensing review.

**Manual VIES validation of the two candidates (2026-11-24)**
- **Method:** Veronica checked each number **manually** in the official European Commission VIES web interface on **24 November 2026**: one check per number, no automation. The source is as reported by Veronica; **the TL has not inspected the evidence file.**
- **Evidence:** `data/verification/germany/EXP-024/exp024_vies_manual_checks.csv`, sha256 `41a16cf71203f44a10a5acefe8ddfcbbb87a7fa65d037ed935c5967dcfe758d7`. It holds 2 records: 2 distinct VAT IDs, 2 VALID, 0 identity confirmations.

| Company (target) | VAT ID | VIES result | Member State | Name returned | Address returned | Request time (as displayed by VIES; time zone not recorded) | Consultation number |
|---|---|---|---|---|---|---|---|
| BASF SE | `[USt-IdNr. withheld]` | **VALID** | DE | `---` | `---` | 20:35:56 | `[request ID withheld]` |
| Fraport AG | `[USt-IdNr. withheld]` | **VALID** | DE | `---` | `---` | 20:37:26 | `[request ID withheld]` |

- **What this establishes (VAT validity):** VIES reported both numbers as **valid at the time of checking**.
- **What it does not establish (company identity):**
  - **VIES returned no name and no address** (`---`) for either number, so it did **not** confirm who holds them.
  - The link between each number and BASF SE or Fraport AG rests **only on the website evidence**: an explicit label on the company's own legal page, next to the entity's name, seat and HRB number.
  - Unlike EXP-023 in the UK, **no name or postcode comparison was possible**.
  - So: **2/2 VIES-valid; 0/2 holder identity independently confirmed.**
- **Scope:** two large listed companies; validity at one point in time. No BZSt check was made (the §18e Nr. 3 route is not available to this project; docs/09 §1).

**~~Independent~~ Reproducibility follow-up: separately implemented reproduction (2026-11-24)** *(Colab, Veronica; results as reported; **the TL has not inspected the artefacts**.)*
- **What it is:** a ~~**independently written**~~ **separately implemented** reproduction test. *(Revised 2026-11-26: it reuses the same regex and classification rules as the recovered notebook cells, so it is implementation-independent, not methodologically independent.)* It re-extracts German identifiers from the **preserved source HTML** and compares them with the original consolidated evidence.
  - It is **not** a recovery or reproduction of the original extraction implementation~~, which remains unlocated~~ (see the reproducibility limitation above). *(Revised 2026-11-26: plausible original code has since been recovered in the working notebook, exact revision unverified.)*
  - ~~The location and version of the new reproduction code are not recorded here.~~ *(Update 2026-11-24: see "Reproduction code preserved" below.)*
- **Results:**

| Measure | Value |
|---|---|
| Preserved HTML files scanned | **25** (22 HTTP 200 pages + 3 saved HTTP 403 response bodies; see the page-count reconciliation below) |
| Candidate occurrences / distinct identifiers | **2 / 2** |
| Original vs reproduced distinct identifier sets | **Exact match**: 0 missing, 0 additional |
| BASF SE | `[USt-IdNr. withheld]`, type `UST_IDNR`, `page_04.html` |
| Fraport AG | `[USt-IdNr. withheld]`, type `UST_IDNR`, `page_01.html` |
| Source HTML hashes | Both pages' SHA256 **match** the original `page_metadata.json` entries |

- **Artefacts (new; the existing EXP-024 artefacts are unchanged):**
  - Reproduction CSV: `data/derived/germany/EXP-024/reproducibility/exp024_independent_reproduction.csv`, SHA256 `d272de8fd8d12979d899e02eea85a7731a0c2388fa493367105952543ac7f1ad`. The file exists, and its hash matches the manifest (Colab check, reported by Veronica).
  - Reproduction manifest: `data/derived/germany/EXP-024/reproducibility/exp024_reproduction_manifest.json`, SHA256 `2de26080b8d6730b3726fd1db0f45c56e6f83c503d2236b0a5ad39ae7936ae6e`.
- **Interpretation:**
  - The two original identifier observations are ~~**independently reproducible**~~ **reproducible by a separate implementation** from the preserved source HTML. *(Revised 2026-11-26: that implementation reuses the same extraction rules, so this is not an independent check of the method.)*
  - The complete distinct identifier set across the 25 preserved pages **matches the original consolidated evidence exactly**.
  - This also confirms that the source pages used are the same ones recorded originally (hash match).
- **What it does not show:**
  - Full-web coverage, completeness of German VAT discovery, or population representativeness. The scope is still the pages preserved from 10 convenience-sampled companies.
  - That the original implementation behaved identically on inputs other than these pages.
  - Correctness beyond agreement. Two extractors agreeing is not ground truth: an identifier missed by both would not show up.
  - **The W-IdNr. path:** no W-IdNr. occurs in these pages, so the reproduction does not test W-IdNr. classification either.
- **Unchanged verification position:**
  - **VIES: both VALID, but no holder name or address returned.**
  - The link to BASF SE and Fraport AG still rests on website evidence only. This reproduction concerns extraction, not validity or holder identity.
- ~~**Open point, page count:** 25 preserved HTML pages against the 22 successful page retrievals reported earlier. The difference is **not explained here**, for example whether the earlier adidas pilot pages are included. It should be reconciled from the manifest.~~
- **Page count reconciled (2026-11-24, Colab check reported by Veronica):**
  - **25 counts preserved HTML files**: the 22 successful HTTP 200 retrievals **plus 3 saved HTTP 403 response bodies** (adidas, E.ON, Mercedes-Benz).
  - **22 counts successful HTTP 200 retrievals only.**
  - **Checks:** manifest HTML files 25; files matched to page metadata 25; unmatched files 0; HTML hash mismatches 0.
  - **Complete page-metadata status counts:** HTTP 200 = 22 · HTTP 403 = 3 · status `None` = 1.
  - The `None` record is the **SAP robots-disallowed attempt**, which has **no HTML file**.
  - *Derived:* 22 + 3 + 1 = 26 metadata records, consistent with the 26 page attempts reported earlier.
  - The 403 bodies are server refusal pages, not company legal pages. Scanning them adds no identifier, and the reproduced set is unchanged.

- **Reproduction code preserved (2026-11-24):**
  - **Module:** `src/vatdisc/germany_reproduction.py` (sha256 `0e9d6e5d07dd77b47a4ddc813bd96aa47430a2c36e9e934f9a98d5da2866d3d3`).
    - It packages **cell 125** of Veronica's notebook ~~`02_discovery_pipeline_013_rev5 (2).ipynb`~~ `02_discovery_pipeline_013_rev5.ipynb` *(filename corrected 2026-11-26)*, as pasted to the TL. The TL did not have the notebook file itself.
      - *(Note 2026-11-26)* The TL has since inspected the current Drive copy of `02_discovery_pipeline_013_rev5.ipynb` read-only and found this reproduction in cell 125. No file named `02_discovery_pipeline_013_rev5 (2).ipynb` was found on Drive. The current copy is the working notebook as last saved (25 November 2026), not a verified copy of the revision present when EXP-024 ran.
    - Its header labels it the **independent reproduction implementation, not the original EXP-024 code**.
      - *(Note 2026-11-26)* The module and the reproduction manifest it writes are kept **unchanged**, so that their recorded hashes stay valid (module `0e9d6e5d…d3d3`; manifest `2de26080…ae6e`). Their wording ("independent reproduction"; "Original EXP-024 extraction code was not recovered", written into the manifest's `limitations` list) reflects what was known on 24 November 2026. It is superseded here: the module is a separately implemented reproduction that uses the same regex and classification rules, and plausible original code has since been recovered (exact revision unverified).
    - The extraction logic, regex, normalisation, classification, comparison, CSV and manifest structure and default output paths are kept.
    - **Packaging changes are listed** in `docs/germany_exp024_reproduction.md`. The one behavioural addition: it **refuses to overwrite** existing outputs, so the recorded artefacts cannot be replaced by a default run.
    - Cells 123 and 124 (spot-check and full-sample comparison) were not supplied and are not packaged.
  - **Run instructions:** `docs/germany_exp024_reproduction.md` (sha256 `4a9365eb…42e6`).
  - **Regression test:** `tests_germany/test_germany_reproduction.py` (sha256 `951b8705…462b`).
    - It checks that BASF `[USt-IdNr. withheld]` (`basf_se/page_04.html`) and Fraport `[USt-IdNr. withheld]` (`page_01.html`) are extracted as `UST_IDNR`.
    - It **skips** when the preserved HTML is absent (not committed, D-010).
    - It sits **outside `tests/`**, so Notebook 02's exact-count guard (141) is unaffected.
    - It is a **narrow regression check on two pages, not evidence of general German identifier coverage.**
  - **Tests run by the TL (2026-11-24):**
    - UK suite `tests/`: **141 passed**.
    - `tests_germany/` in the TL workspace: **2 skipped**. The preserved HTML is not available there, so **the regression test has not yet been run against the real evidence**.
    - **Run on the real preserved pages (Veronica, Colab, 24 November 2026):** `python -m pytest -q -rs tests_germany` → **`2 passed in 5.58s`**, exit code 0, no stderr.
      - This confirms that the ~~independent~~ **separately implemented** reproduction module extracts `[USt-IdNr. withheld]` (BASF SE, `basf_se/page_04.html`) and `[USt-IdNr. withheld]` (Fraport AG, `page_01.html`) as `UST_IDNR` from the **actual preserved HTML**, not from synthetic fixtures.
      - **Scope:** a two-page regression check. It is **not** evidence of general German identifier coverage, W-IdNr. handling, legal validity or holder identity.
      - **It exercises the ~~independent~~ separately implemented reproduction, not the original EXP-024 extraction code~~, which remains unrecovered~~.** *(Revised 2026-11-26: plausible original code has since been recovered, exact revision unverified.)*
    - **Synthetic checks (not evidence):** on a fake project with hand-written pages:
      - the pasted cell 125 code and the module produced a **byte-identical CSV** and manifests equal except `created_utc`;
      - a second default run was refused;
      - the regression test passed (2 passed) against the synthetic pages.
  - **Incidental consistency check:** the synthetic two-row CSV (`basf_se,page_04.html,[USt-IdNr. withheld],UST_IDNR` and `fraport_ag,page_01.html,[USt-IdNr. withheld],UST_IDNR`) has sha256 `d272de8f…f1ad` *(identifiers withheld in this publication copy; the hash was computed on the actual values)*. That is identical to the recorded reproduction CSV hash.
    - So the recorded CSV must contain exactly those two rows, which corroborates its reported content. It also implies that the Fraport folder is named `fraport_ag`.
    - It does **not** show that the real pages produce them; only running the test on the Drive copy does that.
  - **Package version:** unchanged at **0.1.3**. The module is not imported by `vatdisc/__init__.py`, and UK behaviour is unchanged.

**Follow-up research note (2026-11-24): W-IdNr.** *(Desk research by Veronica; not part of the original EXP-024 run; no data or code changed.)*
- **Official format evidence**, from official German tax-authority sources as reported by Veronica (docs/09 §5):
  - The W-IdNr. is `DE` + nine digits + a **five-digit** distinguishing suffix.
  - The published example `DE123456789-00001` is **illustrative only**. It is not a real company's identifier and is not used as one.
  - The W-IdNr. and the USt-IdNr. coexist; the W-IdNr. does not replace the USt-IdNr.
- **Real-world extraction evidence:**
  - **None.** EXP-024 detected 0 W-IdNr.
  - A further search for publicly disclosed, genuine company W-IdNr. examples found **no verifiable real-world identifier**. That is a negative search result, not proof of absence.
- **Consequence:**
  - The W-IdNr. separation is **not empirically validated**.
  - ~~The original extraction code is not preserved, and **has not been reconstructed**.~~ *(Revised 2026-11-26)* Plausible original extraction code has been recovered, but its exact historical revision is not verified. Neither it nor the separately implemented reproduction, which uses the same rules, has been tested on a real W-IdNr.
  - **Real-world W-IdNr. extraction testing remains OPEN.**
- **Addendum (2026-11-24, later): sources and transition rule.**
  - **Sources:** BZSt FAQ (docs/09 S14); BZSt public notice, Bundessteuerblatt 2024 (S5); BZSt introduction announcement (S15).
  - **Historical transition rule** (statutory/administrative, from the public notice; **not an empirical observation**): a USt-IdNr. issued by 30 November 2024 corresponded to a W-IdNr. from 3 December 2024, with the suffix `-00001` appended.
  - **Open question, refined:**
    - Transition rule: **documented**.
    - General reconstruction of a W-IdNr. from a USt-IdNr. for all businesses: **not established**.
    - Real-world extraction and empirical validation: **OPEN**.

**Spend:** £0 reported (VIES is free). **Germany status:** still **partial** (docs/09).

### EXP-025: Norway technical prototype: public Enhetsregisteret API pull · documented 2026-11-24 · Colab or local (Veronica) · ✅ COMPLETED (small technical prototype)
~~*No EXP-024 is recorded in this log. EXP-025 is the ID assigned by Veronica.*~~ *(Update 2026-11-24: EXP-024, the Germany website experiment, is now recorded above.)*
- **Purpose:** check, at small scale, that the public Brønnøysundregistrene API (docs/09, S11) supports the register-first approach for Norway. This is **not** a coverage or accuracy estimate.
- **Artefacts:** reported by Veronica. **The TL has not inspected these files**, and they are kept unchanged.
  - `data/raw/norway/EXP-025/` (raw API responses);
  - `data/derived/norway/EXP-025/norway_entities.csv` (sha256 `9fed8e1fbdd5065c7befc8e941fd540a4556b1897b188792ccda99bfce887251`);
  - `data/derived/norway/EXP-025/norway_entities_audited.csv` (sha256 `f99a95ba4899d6aba6da5183e843fa847f038033dbff9a1bc860c656b3bb62df`);
  - `data/results/norway/EXP-025/manifest.json` (retrieval details; not transcribed here);
  - `data/results/norway/EXP-025/data_quality_audit.json`.

| Observation (as reported) | Value |
|---|---|
| Main-entity query (`enheter`, filter `registrertIMvaregisteret=true`): API-reported result count | **409,095** |
| Main entities extracted | **50** |
| Sub-entity query (`underenheter`): API-reported results / extracted | **5 / 5** |
| Parent-entity lookups for the sub-entities | **5 of 5 succeeded** |
| Total records / unique organisation numbers | **60 / 60** |
| Identifiers that are nine digits **and** pass the modulus-11 checksum | **60 of 60** |
| Missing core fields | **None** |
| Sub-entity → parent relationships resolved | **5 of 5** |
| VAT-registered sub-entities whose parent's VAT indicator is **false** / **true** | **3 / 2** |

**What this shows (verified at prototype scale):**
- The public API can be filtered by the VAT-registration indicator.
- It returns main entities and sub-entities separately.
- Sub-entities can be linked to their parent entities.
- The extracted organisation numbers are well formed.

**What it does not show:**
- **The 50 main entities are a small extract, not a random sample.**
- **409,095 is the API-reported filtered count**, not independently audited population coverage.
- **The 5 sub-entities are the complete result of that specific query at retrieval time**, not necessarily every VAT-related sub-entity outside the endpoint's scope.
- **A valid checksum does not prove VAT registration.** Registration status is **as reported by the register**; it was not independently verified.
- **No currentness, accuracy or coverage figure.**

**New open point:**
- For 3 of the 5 VAT-registered sub-entities, the parent's VAT indicator is false. So **VAT attribution for sub-entities cannot simply be inherited from, or assigned to, the parent**.
- Which organisation number is the VAT number in these cases, and why the indicators differ, is **not established** (docs/09 §9.5, Q4).

**Status:** Norway is **not** fully assessed and **not** production-ready. **Spend:** no paid service reported.
