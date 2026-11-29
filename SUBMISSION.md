# VAT Identifier Discovery: Submission

**Veridion, Data Assets Intern assignment · Version 1.3 · 29 November 2026**

> **How to read this document.**
> - Every figure traces to an experiment (EXP-…, `docs/04_experiment_log.md`), a decision (D-…, `docs/02_decision_log.md`) or a supporting doc named in §13.
> - Values are labelled **measured** (observed in a run or check), **estimate** (statistical inference from a sample) or **illustrative** (arithmetic extrapolation, not a forecast).
> - **Authorship and use of AI tools.**
>   - **My work:** I directed the project and set its research objectives within the brief. I investigated data sources and explored approaches for the UK, Germany and Norway. I ran the experiments in Google Colab and the manual verification checks through the official services (the GOV.UK VAT checker and VIES). I inspected and interpreted the outputs, judged the quality of the evidence, identified limitations and made the project decisions. Decision ownership is recorded in `docs/02_decision_log.md`.
>   - **AI assistance:** I used an AI assistant (Claude, labelled "TL" in the repository) for technical exploration, implementation suggestions and much of the code drafting, debugging and correction, analysis support, research organisation, documentation and consistency checks. I also used ChatGPT for final technical QA, notebook corrections, regression testing support and publication documentation.
>   - **Review:** AI-generated suggestions and code changes were reviewed and tested, through the automated test suite and pilot runs, rather than accepted automatically.
>   - **Responsibility:** the methodology, decisions, interpretation and conclusions are mine, and I am responsible for them.
> - VAT identifiers, personal data and evidence snippets are deliberately **not** reproduced here.

---

## 1. Executive summary

**Question.** Can a UK company VAT dataset be built from the open web, and proven on a sample?

**Short answer: the tested open-web discovery approach does not achieve sufficient coverage or attribution quality for a commercial dataset.**
- On a stratified sample of 400 live companies, a £0 website-discovery pipeline found a checksum-valid VAT candidate for **9 companies**. That is a weighted **candidate discovery yield of ≈ 1.7%** (estimate; approx. 95% CI 0.31–3.06%).
- **All 9 candidate numbers were VALID** on HMRC's checker, but **only 2 strictly matched the target company** on registered name and postcode. **4 were ambiguous and 3 were mismatches.**
- So the hard part is two-sided:
  - **discovery** fails for most companies: 77% never reached a website associated with them;
  - **verification does not solve attribution**: a valid number on a company-looking page often belongs to someone else.

| Finding | Evidence | Why it matters |
|---|---|---|
| The binding constraint is finding the company's own site, not crawl compute | 171/400 no resolving domain; 136/400 no associated site (EXP-022) | More servers will not fix this; a better discovery source might |
| HMRC validity ≠ company identity | 9/9 VALID, 2/9 strict matches (EXP-023) | The customer's failure mode is the **invisible wrong match**, and this is where it comes from |
| Checksums are cheap filters, not evidence | Random 9-digit strings pass at 2–4% (EXP-005) | Necessary, but nowhere near sufficient |
| Germany: a better disclosure law, but weaker public verification | VIES confirmed validity but returned no holder name or address (EXP-024) | UK-style attribution is not possible from VIES for German numbers in the cases checked |
| Norway: the VAT number *is* the organisation number | Public register API with a VAT indicator (EXP-025) | Some markets are a register-join problem, not a search problem: a different product, at a different cost |

**Status:**
- **UK:** proof of concept completed.
- **Germany:** **partial**.
- **Norway:** **preliminary**.
- **Not claimed:** precision, recall or a population false-positive rate, because there is no ground truth.
- **Privacy review:** **not complete** (§10).

## 2. Problem, research question and scope

**The customer problem.** Invoice-to-supplier matching needs the VAT number, which the customer has for about a third of its 40,000 UK suppliers. Name matching is ambiguous, and **a wrong VAT number is worse than a missing one**: it silently corrupts every downstream join.

**Research question.** For UK companies, which sources can yield a VAT number, at what coverage and accuracy, and at what cost? What breaks first at scale?

**Scope and constraints:**
- **UK limited companies** from Companies House. Sole traders and partnerships are **out of scope by construction**, because they are not on the register (`docs/05_sampling_design.md` §1).
- **£0 budget (D-002):** no paid APIs, no card-gated free tiers, no proxies, no new accounts.
- **Verification by manual GOV.UK checks only; never automated or scraped (D-003).**
- **Germany and Norway** are comparative desk research plus small exploratory experiments.

**Three questions are kept separate throughout:**
1. **Discovery:** is there a candidate number?
2. **Verification:** does an authorised service say it is valid?
3. **Attribution:** does it belong to *this* company?

## 3. Data sources and sampling

### 3.1 Sources (full inventory: `docs/03_source_inventory.md`)

| Source | Type | Role | Outcome |
|---|---|---|---|
| Companies House bulk data (snapshot 2026-11-01, 5,711,779 records) | Official registry | Population, frame, matching attributes; **contains no VAT numbers** | Used |
| Company websites (homepage plus legal pages) | Company-published evidence | VAT candidates and company–domain association | Used: the only £0 discovery route |
| Wikidata official-website property | Third-party discovery | Website lookup | **0 entries** for the 400 sample companies (EXP-020) |
| Generated domains plus DNS | Discovery method | Website guessing | Used; the main bottleneck |
| GOV.UK "Check a UK VAT number" | Manual verification | Validity, name and postcode | 9 manual checks (EXP-023) |
| HMRC VAT API | Verification | Bulk checks | **Dead end at £0:** v1.0 switched off 17 Feb 2025; v2.0 needs OAuth credentials, with production review of up to 10 working days (EXP-006; live probe 404/401 in EXP-015) |
| Search APIs (Google CSE, Brave, DuckDuckGo) | Third-party discovery | Find real websites | **Dead end at £0:** Google closed to new customers; Brave needs a card; DuckDuckGo's terms forbid automation (EXP-007) |
| German company websites; VIES | Company evidence; manual verification | Germany comparison | EXP-024 |
| Brønnøysund Enhetsregisteret API | Official registry | Norway comparison | EXP-025 |

**Not tested** (documented as future work, not as findings): Common Crawl, the EORI route, procurement records, council spend and commercial databases.

### 3.2 Sampling (`docs/05_sampling_design.md`; D-004, D-011, D-012)
- **Frame:** 4,212,539 companies: active; private Ltd, PLC or LLP; not dormant; not residents' property management; postcode present.
- **Covered frame:** 4,211,760. The 779 companies with no accounts type had **zero selection probability**. They are reported as under-coverage, with bounds of at most 0.02 pp.
- **Design:** four strata by accounts category (no accounts yet, micro, small, larger or subsidiary), **100 companies each**.
  - Selection is hash-ordered with a fixed seed. The fingerprint was reproduced in Colab (EXP-004).
  - The sample was **drawn before any VAT discovery**, so it is not a sample of companies already known to publish a number.
  - **The sample file is not included in the publication package** because it contains registered-office addresses (D-010). The exact sample cannot be regenerated from the publication package alone: regeneration requires the privately retained Companies House snapshot dated 1 November 2026 (README, *Reproduce*).
- **Why equal allocation:** a simple random sample of 400 would contain about 12 larger companies. Design weights restore frame-level estimates.
  - Worst-case 95% half-width: ±5.57 pp.
  - Kish design effect: 1.28, giving an effective n ≈ 313 (EXP-009).
- **Representativeness:** the weighted sample tracks the frame on jurisdiction, SIC section and age band within sampling error. It represents **the Companies House frame**, not the customer's supplier book, and not sole traders. Results are given per stratum, so a customer could re-weight them.

## 4. Architecture and discovery workflow

```
Companies House sample (400)
  → normalise names, numbers, postcodes                  (src/vatdisc/normalise.py)
  → discover websites: Wikidata + generated domains → DNS
  → polite fetch: homepage + ≤5 same-host legal pages, ≤6 domains/company
       robots.txt per RFC 9309 (D-020); 1 s per host; 10 s timeout; 2 MB cap; no retries
  → company–domain association grade: STRONG / MEDIUM / WEAK / NONE (D-017, D-023, D-025)
  → VAT candidate extraction + HMRC checksum filter        (src/vatdisc/checksum.py)
  → outcome code per company (never a silent "not found")
  → manual GOV.UK verification (D-003) → attribution: name + postcode vs Companies House (D-027)
```

**Design choices that matter for accuracy:**
- **Association is graded, not assumed (D-017).** STRONG needs the company number **and** the registered name, with no conflicting company number on the site. A look-alike site that shows the target company number under another name stays MEDIUM, and the search continues.
- **Prefix-aware company numbers (D-023, D-025).** A pilot exposed a defect that zero-padded `NI` numbers into a different England & Wales company. The fix, plus a cap at MEDIUM for numbers inferred from context, was tested and then confirmed live on the affected company (EXP-018 to EXP-020).
- **robots.txt is honoured, and refusals are recorded as their own outcome.** A 5xx, a 429 or an unreachable robots.txt means *do not fetch*. Those companies are reported as `BLOCKED_BY_ROBOTS`, never as "nothing found".
- **Data minimisation.** No raw HTML is stored for the UK. Snippets are redacted for emails and phone numbers (D-010, D-016).

**Engineering evidence:**
- **Tests:** 141 automated tests (vatdisc 0.1.3). They passed in Colab before the live runs. On 27 November 2026, all 141 tests passed again in both the baseline and revised publication copies. Targeted QA also passed five live-run safeguards, six synthetic archive scenarios, output overwrite protection and an offline end-to-end discovery test. The complete historical notebooks were not rerun.
- **Run discipline:** a checkpoint-and-resume design, one manifest per run, and guards on the code version, test count and sample fingerprint (D-019).
- **Pilot history:** four pilot runs, the first of which failed. Every failed or superseded run is preserved and logged (EXP-012, EXP-015, EXP-018, EXP-020).

## 5. UK results

### 5.1 Checksum validation (EXP-005)
- The validator passed 20 tests and **agreed with python-stdnum on 50,000 random 9-digit numbers** (0 disagreements).
- Random 9-digit strings pass at **2–4%**, so the checksum removes about 97% of noise such as phone numbers and invoice IDs.
- **It proves nothing about registration or ownership.**

### 5.2 Full run EXP-022 (400 companies, measured)

| Outcome | Companies | Share |
|---|---:|---:|
| No candidate domain resolved | 171 | 42.8% |
| Pages fetched, but no site with MEDIUM or STRONG association | 136 | 34.0% |
| Not fetched: robots.txt policy | 54 | 13.5% |
| Associated site, no VAT number on the pages fetched | 30 | 7.5% |
| **Checksum-valid candidate on an associated site** (5 STRONG, 1 MEDIUM) | **6** | 1.5% |
| Checksum-valid candidate only on sites with **NONE** association | **3** | 0.75% |

| Measure | Value | Kind |
|---|---|---|
| Companies with ≥ 1 checksum-valid candidate | 9 / 400 (2.25% unweighted); by stratum S1–S4: 2 / 1 / 2 / 4 | measured |
| Distinct candidate VAT numbers | 9 | measured |
| **Weighted candidate discovery yield** (covered frame) | **≈ 1.684%**, approx. 95% CI 0.31–3.06% | estimate |
| Full-frame bounds, including the 779 uncovered companies | ≈ 1.684–1.703% | estimate |
| Processing-loop wall time | 284 s, with 6 workers; 0 company-level errors | measured |

**Interpretation.** This is a *discovery* yield, not coverage of correct VAT numbers. Absence of a number is **not** evidence that a company is unregistered. The pilot (20 companies, EXP-020) found 0 candidates. Both runs point to the same bottleneck.

### 5.3 Run integrity: disclosed
- **EXP-022 processed and checkpointed all 400 companies, but was not finalised.** The notebook's results step never wrote the four result CSVs, and the run manifest still reads `running`. The cause is unexplained.
- The result tables were **reconstructed read-only from the checkpoint** (D-029; `scripts/reconstruct_exp022.py`). The method was validated byte-for-byte on a simulated run, and the original run folder was left untouched.
- The reconstruction's reconciliation output has **not yet been reviewed by the AI assistant (TL)**.
- An earlier attempt failed because a dependency (`protego`) was missing. It is excluded from all results.

### 5.4 Exploratory manual review (EXP-021; qualitative only)
- **Scope:** 3 pilot companies, reviewed after the pipeline results had been seen, so **not blind and not random** (D-026).
- **Failure modes found:** a name collision with an unrelated business; a website naming a different, possibly predecessor, company number; and a business with social media but no website.
- **It supports no recall or false-negative figure.**

## 6. Manual verification: VAT validity versus company identity (EXP-023)

**Method:**
- Each of the 9 distinct candidate numbers was checked **by hand** on GOV.UK on 24 November 2026.
- Attribution compared HMRC's registered name and postcode with Companies House (D-027):
  - **MATCH:** both agree;
  - **AMBIGUOUS:** exactly one agrees;
  - **MISMATCH:** neither agrees.
- The rule's application was confirmed for all 9 records.

| Website evidence | MATCH | AMBIGUOUS | MISMATCH | Total |
|---|---:|---:|---:|---:|
| STRONG | 2 | 3 | 0 | 5 |
| MEDIUM | 0 | 0 | 1 | 1 |
| NONE | 0 | 1 | 2 | 3 |
| **Total (all 9 HMRC-VALID)** | **2** | **4** | **3** | **9** |

**What this does and does not show:**
- **9/9 VALID, but only 2/9 (22.2%) are strict identity matches.** 3/9 (33.3%) mismatch, and 4/9 (44.4%) are unresolved.
- These are **observed proportions in this verified set**, not a population false-positive rate. The 9 candidates are every candidate found, not a random sample, and there is no ground truth for the 391 companies without a candidate.
- Ambiguous cases are counted **neither as correct nor as false positives**. They may be trading addresses, VAT groups or other businesses, which was not investigated case by case.
- The association grade points the right way: 0 mismatches among the 5 STRONG cases, and 2 of 3 NONE cases mismatched. At n = 5, 1 and 3, this is **descriptive only**.

**Why it matters.** Only 2 of 9 HMRC-valid numbers achieved a strict identity match. The other 7 failed to establish a strict match: 3 were mismatches and 4 remained ambiguous.

## 7. Germany: EXP-024 (status: **partial**)

**Desk findings** (`docs/09_international_DE_NO.md` §1–§8, verified against official sources):
- The USt-IdNr. (the VAT ID) is distinct from the Steuernummer and the W-IdNr.
- §5(1) no. 6 DDG requires in-scope providers to disclose their USt-IdNr. or W-IdNr. **when they hold one**.
- BZSt confirmation of German VAT IDs (§18e Nr. 3 UStG) is limited to qualifying electronic-interface operators, so it is **not available to this project**.
- There is **no public German VAT-ID lookup or discovery service**.

**Experiment (measured; convenience sample, not representative):**

| Item | Result |
|---|---|
| Sample | 10 large listed companies, chosen before any identifier was looked up |
| Homepages | 6 HTTP 200 · 3 HTTP 403 (refused) · 1 robots-disallowed |
| Pages | 26 attempts, 22 retrieved |
| USt-IdNr. candidates | **2** (BASF SE, Fraport AG), each explicitly labelled on an official legal page; 0 W-IdNr. |
| VIES (manual, 24 Nov 2026) | **Both VALID**, but name and address were returned as `---`: **no holder identity** |
| Reproducibility | Candidate-extraction logic from the original Germany EXP-024 work has been **recovered** from the working Colab notebook, but the exact notebook revision present when EXP-024 ran is **not verified**. A **separately implemented** reproduction, which reuses the same regex and classification rules (implementation-independent, **not** methodologically independent), matched the identifier set exactly across 25 preserved HTML files, and a 2-page regression test passed on the real pages (the pages and the test are kept privately) |

**Limitations:**
- 2/10 is descriptive. The 8 companies without a candidate are **not** evidence of having no VAT ID: 4 were never fetched because of HTTP 403 or robots, and 4 had no match on the pages fetched.
- Attribution rests on website evidence alone.
- W-IdNr. extraction is untested, because no verifiable genuine example could be found.

**Implication.** Germany looks **easier for discovery** (a statutory disclosure duty) but **harder for attribution** (VIES gave validity only in these checks). The UK pipeline's fetching transfers. Its verification and attribution would have to be rebuilt.

## 8. Norway: EXP-025 (status: **preliminary**)

**Desk findings:**
- A VAT-registered entity's VAT number **is** its nine-digit organisation number ("MVA" suffix).
- The public Enhetsregisteret API exposes a VAT-registration indicator.
- The full VAT Register (history, joint registrations) is **restricted** (`docs/09_international_DE_NO.md` §9).

**Prototype (measured):**
- 409,095 main entities reported by the API for the VAT filter, of which **50 were extracted**.
- 5/5 sub-entities extracted, with parents resolved.
- **60 records; all 60 are nine-digit and modulus-11 valid.**
- In **3 of 5** VAT-registered sub-entities, the parent's VAT indicator is false.

**Limitations:**
- This is not a random sample. 409,095 is the API's own count, not audited coverage.
- Registration status is as the register reports it, and a checksum does not prove registration.
- Sub-entity attribution is unresolved, and the API-pull code is not in the repository inspected by the AI assistant (TL).

**Implication for market prioritisation (hypothesis).** Markets where the VAT number is derivable from a public register identifier are likely the cheapest to cover and the easiest to attribute: discovery becomes a join. The UK is at the other end, and Germany sits between them. This ranking comes from desk research plus small tests, **not** from measured cost.

## 9. Economics, scaling and operational feasibility

**Actual PoC spend: £0** (D-002). People's time was not costed (`docs/06_economics.md`).

| Measure | Value | Kind |
|---|---|---|
| Throughput | 400 companies in 284 s, so 1.41 companies/s (0.71 s each, 6 workers) | measured |
| Domain attempts | 3,771 (≈ 9.43 per company) | reported from the reconstruction; not yet reviewed by the AI assistant (TL) |
| 40,000 suppliers at that rate | ≈ 7.9 h of processing loop | **illustrative** |
| 4.2M companies at that rate | ≈ 831 h | **illustrative** |
| Verification queue at frame scale | ≈ 71,000 companies with a candidate (range ≈ 13k–129k) | **illustrative**, from the yield estimate |
| Companies processed per strict match in the PoC | 400 ÷ 2 = 200 | measured; highly unstable at n = 2 |

**Why this matters.** **Cost per correctly matched company is driven by low discovery yield and weak attribution, not by crawling.** The cost model therefore gives formulas and cost categories (search API, compute, verification, human review, legal) without invented prices. Every price is marked *needs quote*.

**Illustrative production cost scenario (assumptions, not quotations):**

| Component | Assumption | Cost per company processed |
|---|---|---:|
| Search API | 3 queries at £0.005 each | £0.01500 |
| Compute | £0.10/hour at observed throughput | £0.00002 |
| Verification and review | £1 per candidate at 1.684% yield | £0.01684 |
| **Total** | | **£0.03186** |

This corresponds to approximately £1,274 for 40,000
companies processed. It excludes fixed engineering,
licensing, maintenance and governance costs.
A paid discovery source could change both yield and
throughput. These assumptions are illustrative,
not measured costs or supplier quotations.

**What breaks first** (`docs/07_scaling.md`, ranked by PoC evidence):
1. Discovery coverage.
2. Attribution quality.
3. Manual verification: infeasible at about 71k candidates. It needs HMRC API access, whose terms have not been reviewed.
4. Politeness and blocking. **Proxies are not a remedy.**
5. Legal controls.
6. Freshness.

**What to monitor:**
- the outcome mix per stratum;
- the robots-block and fetch-error rates;
- the candidate rate on weak sites;
- the HMRC invalid rate and the MATCH, AMBIGUOUS and MISMATCH mix;
- per-company attempt invariants;
- **run completeness**: EXP-022 shows a run can stop silently at `running`.

## 10. Privacy, legal, licensing and governance (`docs/08_legal_governance_risk.md`)
**Not legal advice. No qualified legal or data-protection review has been carried out.**

| Area | Position |
|---|---|
| Personal data | Sole-trader VAT registrations, directors' home addresses used as registered offices, and names in snippets may be personal data. Author approved scoped publication on 29 November 2026; full D-010 review remains open (exhaustive contextual review, private-storage access and source terms unverified). See `docs/privacy_review_checklist.md`. |
| Website access | robots.txt is followed; this is **not** legal permission. Site terms, copyright and database rights were not reviewed |
| UK disclosure law | SI 2015/17 reg. 25 requires name, number and registered office on company websites, **not** a VAT number. SI 2002/2013 reg. 6(1)(g) requires a VAT number only for information-society-service providers with VAT-able activity (`docs/08_legal_governance_risk.md` §1.4) |
| Verification services | GOV.UK checker used manually only. HMRC API, GOV.UK and VIES terms are not cited [to confirm] |
| Licences | Companies House: OGL v3.0. Wikidata: CC0. Norway: NLOD per an earlier desk note, **not re-checked**. Unknown terms are marked [TO CONFIRM] in `docs/03_source_inventory.md` |
| Top risk | **False attribution** (risk R1: high likelihood, high impact). Mitigated by evidence grades, the D-027 classes, never counting ambiguous cases as correct, and mandatory human review |

**Repository safeguards (D-010):**
- **Raw data stays out of Git:** `data/raw/`, which holds the German HTML pages and the Norwegian API responses, is excluded.
- **Publication package (26 November 2026):** built from an explicit file list (`PUBLICATION_MANIFEST.md`). Run folders, `data/derived/`, `data/verification/`, the original sample file and the manual-audit record are kept privately and are **not included**.
- **Originals are never redacted in place.** Publication copies are separate, and each needs its own review.

## 11. Limitations, open questions and outstanding work

| Limitation | Effect |
|---|---|
| No ground truth | No precision, recall, false-negative rate or population false-positive rate can be claimed |
| n = 9 verified candidates | Every proportion in §6 is descriptive |
| Frame excludes sole traders and partnerships | Results do not describe the wider supplier population |
| Name-guessed domains; no search API at £0 | Coverage is understated relative to a funded pipeline; by how much is **unmeasured** |
| EXP-022 not finalised; reconstruction not yet reviewed by the AI assistant (TL) | The figures rest on a read-only reconstruction, validated on a simulation |
| Germany and Norway samples are exploratory | No cross-country rates; Germany partial, Norway preliminary |
| German candidate-extraction logic recovered; exact historical notebook revision unverified. This is not the complete original EXP-024 pipeline | The observations were reproduced by a separate implementation of the same extraction rules. That confirms the result on the preserved pages, but it is not an independent check of the extraction method |

**Remaining research gaps and production prerequisites** (`docs/01_requirements_traceability.md`):
- **R2 (sources) is partial.** The inventory exists, but these remain:
  - side experiments E5–E9 and E11 (Common Crawl, procurement, council spend, EORI, commercial databases, base rates);
  - complete dead-end records for every relevant source;
  - licences and terms [TO CONFIRM];
  - a "non-obvious findings" section;
  - UK VAT-invoice requirements, and VIES for UK numbers.
- **R9 (economics) is partial:** no supplier quotes; manual check and review times were not measured.
- **Author approved scoped publication on 29 November 2026; full D-010 review remains open (exhaustive contextual review, private-storage access and source terms unverified).**
- **Germany:** Q1–Q3 open (verification data, register access and frame, portability). **Norway:** §9.5 open questions, including sub-entities, joint registrations and the reuse licence.

**Future work, as proposals (none implemented):**
1. Test a paid search or SERP API on the same 400 companies to measure the coverage lever.
2. Assess bulk corpora (Common Crawl) for cost per page.
3. Add a labelled audit sample to measure precision.
4. Obtain production HMRC API access under its terms.
5. Check conflicting company numbers against a register that includes dissolved companies.

## 12. Conclusion and recommendations

**Conclusion.** This proof of concept does not support selling a UK VAT dataset built using the tested open-web discovery approach. Further discovery sources and a larger labelled verification study would be needed before reconsidering commercial viability.
- The tested discovery approach yields candidates for roughly 2% of companies (estimate).
- Of the candidates found, most valid numbers could not be strictly attributed to the target company.
- The verifier confirms numbers, not ownership.
- The PoC's value is in showing **where** the problem breaks: discovery coverage first, attribution second. Compute and crawling are not the constraint.

**Recommendations** (proposals for discussion; none has been tested at scale):
1. **Never ship a number on HMRC validity alone.** Require name and postcode attribution, and route every AMBIGUOUS and MISMATCH case to human review, with confidence and provenance per record.
2. **Measure before buying.** Run a controlled test of one paid discovery source (a search API or a bulk corpus) against this same sample before committing budget. Coverage is the lever most likely to move.
3. **Prioritise register-first markets** such as Norway once the indicator's semantics are confirmed. Treat Germany as a **verification and attribution** problem, not a discovery one.
4. **Build accuracy measurement in from the start:** a labelled audit sample and drift monitoring. Without them, "how can errors be detected at scale?" has no answer.
5. **Complete legal and privacy review before any productisation:** source terms, database rights, HMRC API terms, the GDPR position for sole traders, and the D-010 sign-off.

## 13. Supporting files

| Topic | File |
|---|---|
| Requirements and status | `docs/01_requirements_traceability.md` |
| Decisions | `docs/02_decision_log.md` |
| Sources | `docs/03_source_inventory.md` |
| Experiments (EXP-001 to EXP-025) | `docs/04_experiment_log.md` |
| Sampling | `docs/05_sampling_design.md` |
| Economics | `docs/06_economics.md` |
| Scaling and operations | `docs/07_scaling.md` |
| Legal, governance and risk (draft) | `docs/08_legal_governance_risk.md` |
| Germany and Norway | `docs/09_international_DE_NO.md` |
| UK results analysis | `docs/11_results_analysis.md` |
| Privacy review checklist (not complete) | `docs/privacy_review_checklist.md` |
| German reproduction instructions | `docs/germany_exp024_reproduction.md` |
| Code | `src/vatdisc/`, `scripts/`, `notebooks/01_companies_house_ingest_and_sample.ipynb`, `notebooks/02_discovery_pipeline.ipynb` |
| Tests | `tests/` (141). The 2-test Germany regression suite is kept privately with the HTML pages it needs |
| Sample | `data/sample/sample_manifest.json` and the aggregate tables in `data/sample/`. The sample file itself is kept privately; exact regeneration needs the 2026-11-01 snapshot (README, *Reproduce*) |
| Publication contents and sanitisation | `PUBLICATION_MANIFEST.md` |
