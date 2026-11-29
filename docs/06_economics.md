# 06 — Economics: actual PoC spend and production cost structure

**Status 2026-11-24.** A first version for Part 3 of the assignment.
- It uses **only established measurements** from the experiment log, plus arithmetic on them.
- **No supplier prices are used.** Every production cost item is a category that needs a quote or a measurement.
- **Nothing here is a production forecast.**

**Labels**
- **[MEASURED]:** recorded in docs/04 (EXP-020, EXP-022, EXP-023).
- **[REPORTED]:** reported by Veronica from run outputs; the TL has not inspected the file.
- **[DERIVED]:** arithmetic on measured or reported values.
- **[ILLUSTRATIVE]:** a linear extrapolation; **not a forecast**.
- **[NEEDS QUOTE]** / **[NEEDS MEASUREMENT]:** an input that must be obtained before any cost figure is given.

## 1. Actual PoC expenditure: £0
- **Spend: £0** (D-002). No paid API, dataset, proxy or tool was used, as far as the logs show (C1). Data and services used:
  - Companies House bulk data (Open Government Licence);
  - Wikidata;
  - direct website fetching;
  - the GOV.UK VAT checker, manually (EXP-023);
  - Colab.
- **Not costed: people's time.** The TL time and Veronica's manual work (nine GOV.UK checks, reviews) are not priced. **The time per manual check was not recorded** [NEEDS MEASUREMENT].
- PoC spend is reported **separately** from every production estimate below and is never blended with them.

## 2. Established measurements

| Input | Value | Label | Source |
|---|---|---|---|
| Companies processed (EXP-022, full mode) | 400 (100 per stratum) | MEASURED | EXP-022 |
| Processing-loop wall time (`sessions[0].wall_seconds`) | **284 s** | MEASURED | EXP-022 (manifest) |
| Worker threads (`config.MAX_WORKERS`) | **6** | MEASURED | EXP-022 (manifest) |
| Domain attempts (rows in the reconstructed `domain_attempts.csv`; one row per domain tried, each with at most the homepage plus 5 legal pages fetched) | **3,771** | REPORTED (2026-11-24) | D-029 reconstruction; not yet in a TL-reviewed reconciliation |
| Companies with a checksum-valid VAT candidate | 9 (9 distinct VAT numbers) | MEASURED | EXP-022 |
| HMRC-valid / strict entity match / ambiguous / mismatch | 9 / 2 / 4 / 3 (of 9) | MEASURED | EXP-023 |
| Run integrity | Processed and checkpointed 400/400, but **not finalised**: manifest still `running`, final CSVs absent. Tables reconstructed read-only (D-029) | MEASURED | EXP-022 |
| Pilot cross-check (run 4) | 20 companies, 14 s wall time, 185 attempts, 6 workers | MEASURED | EXP-020 |

**Not available:**
- `total_company_seconds` for EXP-022 (the manifest was not finalised);
- pages fetched per company;
- bytes downloaded;
- manual verification time.

## 3. Observed throughput [DERIVED]

| Metric | Calculation | Value |
|---|---|---|
| Companies per second | 400 ÷ 284 | **1.41 /s** (≈ 84.5 /min, ≈ 5,070 /h) |
| Wall time per company | 284 ÷ 400 | **0.71 s** |
| Worker-seconds per company (**upper bound**: assumes all 6 workers busy throughout) | 284 × 6 ÷ 400 | 4.26 s |
| Worker-hours per 1,000 companies (upper bound) | 4.26 × 1,000 ÷ 3,600 | ≈ 1.18 |
| Domain attempts per company | 3,771 ÷ 400 | ≈ 9.43 |
| Domain attempts per second | 3,771 ÷ 284 | ≈ 13.3 |
| Pilot cross-check (run 4) | 20 ÷ 14 ; 185 ÷ 20 | 1.43 companies/s ; 9.25 attempts/company |

- **Run 4 and EXP-022 are consistent with each other.** That shows two runs agree; it is **not** evidence that throughput stays linear at larger scale.
- **Setup overhead is excluded.** From the run-ID time (21:54:49Z) to the session finish (22:00:16Z) is about 327 s, so roughly 43 s went on setup, tests and the Wikidata query outside the processing loop. This is approximate, because the run ID is set when the run folder is created.

## 4. Illustrative linear extrapolation [ILLUSTRATIVE; NOT A PRODUCTION FORECAST]
> **These figures only scale the observed 400-company rate (0.71 s per company, 6 workers, one Colab session, £0 configuration) linearly. They are not production forecasts.** Real runtime would differ for the reasons in §5. Wall-time arithmetic is not a cost estimate.

| Scale | Processing-loop wall time at 0.71 s/company | Worker-hours (upper bound) | Domain attempts at 9.43/company |
|---|---|---|---|
| 10,000 companies | ≈ 7,100 s ≈ **2.0 h** | ≈ 12 | ≈ 94,300 |
| 40,000 (the brief's supplier book) | ≈ 28,400 s ≈ **7.9 h** | ≈ 47 | ≈ 377,100 |
| 100,000 | ≈ 71,000 s ≈ **19.7 h** | ≈ 118 | ≈ 942,800 |
| **4,212,539** (UK sampling frame) | ≈ 2,990,900 s ≈ **831 h ≈ 34.6 days** | ≈ 4,985 | ≈ 39.7 million |

- **Verification workload (sizing only).** If the weighted candidate discovery yield (≈ 1.684%, approx. 95% CI 0.31–3.06%; docs/11) applied to the covered frame (4,211,760), roughly **71,000** companies would carry a candidate (range about **13,000–129,000**).
  - This is **not** a prevalence of VAT registration, and **not** a count of correct VAT numbers.
  - It only shows the order of magnitude of the queue for verification and attribution.

## 5. Why real runtime would differ
- **Domains per company vary.** Name length and variants change the number of guesses, and the stop-at-STRONG rule changes how many are tried (EXP-020 addendum).
- **Network latency and timeouts.** A 10 s timeout per fetch, up to 6 fetched domains and up to 5 legal pages make slow hosts dominate the tail.
- **robots.txt.** Each new host means a robots.txt request, and blocked sites end early (54 `BLOCKED_BY_ROBOTS` in EXP-022). The mix changes with the population.
- **Retries.** None in the PoC (`RETRIES: 0`). Production would add retries, and therefore time.
- **Rate limits and per-host politeness.** A 1 s per-host delay. Shared hosting, DNS resolvers and sites may throttle a larger crawl.
- **Host blocking.** Sites may block a high-volume crawler. **Proxies must not be used to get around blocking** (docs/12 §4).
- **Worker concurrency.** Capped at 6 in the PoC. Scaling up moves the bottleneck to bandwidth, DNS and politeness, not CPU.
- **Source coverage.** A better discovery source (search API, bulk corpus, register) changes the work per company entirely.
- **Population mix.** The sample has 100 per stratum; frame-weighted strata differ in website presence and structure.
- **Operational failures.** Session limits, disconnects and finalisation failures, as in EXP-022, add re-runs and recovery time.

## 6. Production cost structure (categories only; no prices)

| Category | Unit or driver | PoC evidence | What is needed | Fixed or variable |
|---|---|---|---|---|
| Engineering (build, maintain) | People-weeks | PoC built between 2026-11-20 and 2026-11-24 (dates from the logs); effort was not recorded or costed | Staffing plan and day rates [NEEDS QUOTE] | Mostly fixed |
| Compute for crawling and extraction | Worker-hours | ≈ 1.18 worker-h per 1,000 companies (upper bound, §3) | Instance pricing [NEEDS QUOTE]; utilisation at scale [NEEDS MEASUREMENT] | Variable |
| Bandwidth and egress | GB fetched | Not recorded | Bytes per company [NEEDS MEASUREMENT]; pricing [NEEDS QUOTE] | Variable |
| Website discovery: search or SERP API | Queries per company | None (excluded at £0, D-008) | Price and terms [NEEDS QUOTE; the Brave price in docs/00 §G is from 2026-11-20, unverified, and **not used**]; hit rate [NEEDS MEASUREMENT] | Variable |
| Bulk web corpus (e.g. Common Crawl) | Compute to query and process | Not tested (E8) | Measurement [NEEDS MEASUREMENT] | Variable |
| Commercial data (websites or VAT IDs) | Licence | Not reviewed (E9) | Licence fee **and resale rights** [NEEDS QUOTE] | Fixed or variable |
| VAT verification at scale | Checks per candidate | Manual GOV.UK, 9 checks (EXP-023); time not recorded | HMRC API access, terms and rate limits [NEEDS REVIEW]; manual time per check [NEEDS MEASUREMENT] | Variable |
| Human review and annotation | Minutes per ambiguous or mismatched case | 7 of 9 candidates were not strict matches (EXP-023; n too small for a rate) | Review time per case [NEEDS MEASUREMENT]; labour rate [NEEDS QUOTE] | Variable |
| Storage and provenance | GB stored; retention | Small at PoC scale | Retention policy (D-010) | Small, variable |
| Monitoring and refresh | Re-crawl and re-verify cadence | Not designed yet | Cadence decision; measured drift [NEEDS MEASUREMENT] | Recurring |
| Legal and compliance | Reviews, DPIA, terms | Not done (docs/08 not written) | Legal review [NEEDS QUOTE] | Fixed plus recurring |
| Proxy infrastructure | — | Not used | Only for reliability, never evasion. Likely unnecessary | — |

## 7. Unit-cost formulas
Let *F* be fixed costs and *V* variable costs for a run over *N* companies.
- **Cost per company processed** = (*F* + *V*) ÷ *N*
- **Cost per candidate** = (*F* + *V*) ÷ (companies with a candidate)
- **Cost per verified identifier** = (*F* + *V* + verification cost) ÷ (HMRC-valid numbers)
- **Cost per correctly matched entity** = (*F* + *V* + verification cost + review cost) ÷ (strict MATCH)

**PoC denominators (descriptive, EXP-022 and EXP-023):** 400 companies processed → 9 with a candidate → 9 HMRC-valid → **2 strict matches**.
- In this sample, that is **200 companies processed per strict match** (400 ÷ 2).
- This shows that the **cost per correctly matched entity is dominated by low discovery yield and weak attribution, not by crawling.**
- It is **not** a precision, prevalence or production rate. With 2 matches, it is highly unstable.

## 8. Operational economics by country [QUALITATIVE ASSESSMENT; no cost figures]

| | UK: web discovery (tested) | Germany: Impressum route (partial desk research) | Norway: register-first (preliminary, untested) |
|---|---|---|---|
| Main variable cost | Crawling, plus manual or API verification, plus attribution review | Crawling (German extraction rules), plus verification and attribution | Bulk download or API calls; little crawling |
| Attribution cost | High: name and postcode review (EXP-023: 7/9 not strict matches) | Possibly higher if the public verifier returns no name or address (Q1) | Low for main entities (VAT number = organisation number); open for sub-entities and joint registrations |
| Coverage limit | Websites that show a VAT number | In-scope providers that hold a VAT ID and comply with §5 DDG (unmeasured) | Entities with the public indicator; type coverage open |
| Monitoring | Re-crawl and re-verify | Re-crawl and re-verify | Periodic register snapshots and indicator diffs (hypothesis) |
| Evidence | EXP-022, EXP-023 | docs/09 §1–§8 | docs/09 §9 |

## 9. Remaining gaps
- **No supplier prices** (every [NEEDS QUOTE] item).
- **Measurements still needed:** manual check time, review time per case, bytes per company, pages per company.
- **HMRC API terms** for production verification have not been reviewed.
- **No production scenario has been costed.** A cost table (format still to be decided by Veronica, docs/12 §4) waits for the inputs above.
- The **3,771** figure is as reported. It should be confirmed through the TL review of the reconstruction outputs (docs/12, D20).
- **Not claimed:** precision, recall, false-positive rate or population prevalence.
