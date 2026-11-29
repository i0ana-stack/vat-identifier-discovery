# 11 — Results Analysis: UK proof of concept (EXP-022)

**Status 2026-11-24 (corrected the same day after Veronica inspected the run folder in Google Drive).**
- This analyses run `run_20261123T215449Z` (mode `full`, vatdisc 0.1.3, nb02-rev5, `MAX_WORKERS` 6).
- **Processing is complete; the run is NOT finalised.**
  - All 400 companies were processed and written to `checkpoint_companies.jsonl`.
  - The notebook's final results step did not complete. The four result CSVs (`company_outcomes.csv`, `domain_attempts.csv`, `vat_candidates.csv`, `pipeline_errors.csv`) were **never written**, and the manifest status remains `running`.
  - Full details: `docs/04_experiment_log.md`, EXP-022 and its correction.
- **Where the figures come from.** They were checked and reported by Veronica from the run's records. They did **not** come from final result tables, which do not exist. **How they were derived has not yet been documented.** The TL has not inspected the run files.
- **HMRC verification (EXP-023, 24 November 2026, manual GOV.UK checks):** all **9** distinct candidate numbers are **VALID**. Entity attribution: **2 MATCH · 4 AMBIGUOUS · 3 MISMATCH**.
- **Not claimed:** precision, recall, false-negative rate, a population false-positive rate or population prevalence.

## 1. Headline

| Measure | Value | Kind |
|---|---|---|
| **Run** | | |
| Companies processed and checkpointed | 400 / 400 (100 per stratum). Run **not finalised**: the final result CSVs were not written | observed |
| Company-level errors | 0 | observed |
| Session wall time (processing loop, `sessions[0].wall_seconds`) | 284 s, with `MAX_WORKERS` 6 | observed |
| **Companies** | | |
| Companies with ≥ 1 checksum-valid VAT candidate | **9 / 400** (2.25% unweighted) | observed |
| … of which the candidate is on a site with MEDIUM or STRONG association evidence | 6 (5 STRONG, 1 MEDIUM) | observed |
| … of which the candidates are only on sites with NONE association evidence | 3 | observed |
| **VAT numbers** | | |
| Distinct candidate VAT numbers | 9 | observed |
| Unique company / domain / VAT combinations | 10 | observed |
| HMRC checks performed (EXP-023) | 9 of 9 distinct numbers checked manually on GOV.UK: **9 VALID** | observed |
| Entity attribution (D-027) | **2 MATCH · 4 AMBIGUOUS · 3 MISMATCH** | observed |
| **Estimate** | | |
| **Weighted candidate discovery yield, covered frame** | **≈ 1.684%**, approx. 95% CI **0.31% – 3.06%** | estimate (stratified estimator) |

## 2. Where the 400 companies ended up
These are the definitions from `classify_outcome` in `src/vatdisc/discover_web.py`. The discovery stage fetches at most 6 domains per company, and the homepage plus at most 5 legal pages per domain (D-014).

| Outcome | Companies | Share (unweighted) | What it means |
|---|---|---|---|
| `NO_DOMAIN_RESOLVED` | 171 | 42.8% | None of the candidate domains (name guesses, plus any Wikidata website) resolved, so no page could be fetched |
| `NO_ASSOCIATED_SITE_FOUND` | 136 | 34.0% | At least one page was fetched and searched, but no site reached MEDIUM or STRONG association evidence (the best grade was WEAK or NONE), and no VAT candidate was found |
| `BLOCKED_BY_ROBOTS` | 54 | 13.5% | Every resolving domain was refused under the project’s robots.txt policy (D-020): either its rules disallow the crawler, or robots.txt was unreachable (5xx, 429 or network failure). Nothing was fetched. A robots.txt returning a 4xx error *permits* fetching, so it does not lead here. |
| `ASSOCIATED_SITE_NO_VAT_FOUND` | 30 | 7.5% | A site with MEDIUM or STRONG association evidence was found, but no VAT candidate appeared on the pages fetched |
| `VAT_CANDIDATE_ON_ASSOCIATED_SITE` | 6 | 1.5% | A checksum-valid candidate on a site with MEDIUM or STRONG association evidence |
| `VAT_CANDIDATE_ON_WEAK_SITE` | 3 | 0.75% | Checksum-valid candidates only on sites below MEDIUM. Here all three had NONE association evidence. |

Association evidence means a site refers to the company. It is not proof that the company owns the site (D-017).

**Reading this as a funnel** (unweighted, descriptive):
- **171** companies (42.8%) had no resolving domain, so no page could be searched.
- **54** (13.5%) had resolving domains but were not fetched, under the project’s robots.txt policy.
- **136** (34.0%) had pages fetched and searched for VAT numbers, but no site reached MEDIUM or STRONG association evidence, and no candidate was found.
- **36** companies reached a site with MEDIUM or STRONG association evidence (30 + 6). **6** of them showed a checksum-valid VAT candidate there.
- **3** companies had candidates only on sites with NONE association evidence. These numbers may belong to another business.
- **The main bottleneck is finding the company's own site:** 307 companies (171 + 136; 77%) ended with no resolving domain or no associated site.
- The VAT extraction step itself ran on every fetched page. The 3 weak-site candidates show that it also runs on pages below MEDIUM.

These shares describe this sample only. They are not population estimates.

## 3. By stratum

| Stratum | Candidate-bearing companies | n | N_h (frame) |
|---|---|---|---|
| S1 no accounts yet | 2 | 100 | 1,129,631 |
| S2 micro | 1 | 100 | 1,591,862 |
| S3 small | 2 | 100 | 1,358,986 |
| S4 larger or subsidiary | 4 | 100 | 131,281 |

- The counts are too small to rank the strata with confidence.
- S4 has the highest count but carries 3.1% of the frame weight, so it moves the weighted estimate little.

## 4. Weighted estimate: method and limits
- **Estimator:** the stratified estimator p̂_st = Σ W_h·p̂_h, with stratified variance and a normal approximation (docs/05 §6; D-012).
- **Result:** ≈ 1.684%, SE ≈ 0.70 pp, 95% CI ≈ 0.31%–3.06%. The TL re-computed this with `vatdisc.estimate.stratified_proportion` from the reported stratum counts.
- **Caveats:**
  - With 9 positive companies, a normal-approximation interval is rough.
  - The **779 `OTHER`** companies had zero selection probability (D-011). This is a stated coverage limitation; the full-frame bounds are about 1.684%–1.703% (docs/05 §4).
  - The stratum counts behind the estimate come from the run's records, not from a finalised results table (see the status note at the top).
- **The estimate covers the Companies House frame only**, not sole traders or partnerships (docs/05 §1).
- **It is a *discovery* yield, not a coverage of correct VAT numbers.** It counts the 3 NONE-association companies. All 9 candidate numbers are HMRC-valid, but only 2 strictly match their target company (EXP-023). **No population estimate is made** of the share of companies with a correctly attributed VAT number.

## 4a. HMRC verification and entity attribution (EXP-023)
**HMRC validity and entity attribution are different questions.** All 9 distinct candidate numbers were checked manually on the GOV.UK checker on 24 November 2026, and **all 9 are VALID**. The attribution rule (D-027):
- **MATCH:** the normalised registered name and postcode both agree with the target Companies House company;
- **AMBIGUOUS:** exactly one agrees;
- **MISMATCH:** neither agrees.

| Website evidence (verification tier) | MATCH | AMBIGUOUS | MISMATCH | Total |
|---|---:|---:|---:|---:|
| STRONG (T1_strong_association) | 2 | 3 | 0 | 5 |
| MEDIUM (T2) | 0 | 0 | 1 | 1 |
| NONE (T3) | 0 | 1 | 2 | 3 |
| **Total** | **2** | **4** | **3** | **9** |

- **Strict confirmed entity match: 2/9 (22.2%).**
- **Observed mismatch: 3/9 (33.3%).** This is the proportion in this manually verified candidate set, **not a population-wide false-positive rate**.
- **Ambiguous: 4/9 (44.4%).** Unresolved, and **not** counted as false positives.
- **STRONG tier (n = 5): 2 MATCH, 3 AMBIGUOUS, 0 MISMATCH.** Descriptive only; no reliable error rate at this n.
- **Main lesson:** a valid VAT number on a website is not evidence that it belongs to the target company. Without attribution, 7 of the 9 HMRC-valid numbers would have been attached to a company they do not strictly match.

**Rule-application check: ~~pending~~ RESOLVED (2026-11-24).** `scripts/build_hmrc_register.py score` labels two edge cases `AMBIGUOUS` where the D-027 rule would not:
- a **different name** with a postcode in the **same district only** (`SAME_DISTRICT`), which the rule calls `MISMATCH`;
- any comparison where the HMRC name or postcode is **missing**.

~~Whether the 4 `AMBIGUOUS` rows were produced by that mode, and whether any of them is such a case, has not been confirmed to the TL. Until it is, the 4/3 split between `AMBIGUOUS` and `MISMATCH` is as reported.~~

**Resolution (Veronica, 2026-11-24).** She checked all 4 `AMBIGUOUS` rows against the D-027 rule:
- 3 rows: name agrees, postcode does not;
- 1 row: postcode agrees, name does not.

In each case exactly one attribute agrees, so the class is correct. **No row is `SAME_DISTRICT` or `MISSING`.**

In the register, the non-agreeing value is labelled `MISMATCH`, where the builder's `score` mode would say `DIFFERENT`; the meaning is the same. Veronica confirms the rule against **all nine records**. **The classification stands unchanged: 2 MATCH, 4 AMBIGUOUS, 3 MISMATCH.** The register was not modified. The TL has not inspected it; this resolution is as reported by Veronica.

## 5. What cannot be claimed
- **That the run was formally completed, or that its final result files exist.** They do not.
- **That HMRC validity means correct attribution:** 9/9 numbers are VALID, but only 2/9 are strict matches.
- **Precision, recall, false-negative rate, a population false-positive rate or population prevalence.** EXP-023 gives observed proportions in a set of 9 verified candidates only. There is no ground truth for the companies where no candidate was found. The 3-company manual review (EXP-021, D-026) cannot be used for these.
- **That a company without a candidate is not VAT registered.** Absence of a number is not evidence of non-registration.

## 6. Next steps
1. **Produce EXP-022's result tables and document how they were derived.** This is a decision for Veronica:
   - **Option 1:** finalise in the notebook. This writes files into the run folder and appends a session to its manifest.
   - **Option 2:** derive the tables read-only from `checkpoint_companies.jsonl` into a separate location, leaving the run folder untouched.

   Until then, the figures above rest on an undocumented derivation.

   *Update 2026-11-24:* option 2 was chosen (D-029) and run by Veronica, who reports success (46 candidate rows). The TL has not yet reviewed the reconciliation against the figures above.
   *Verification preparation:* `scripts/build_hmrc_register.py` produces the 9-row register. **Of the verification work, only the manual GOV.UK checks need HMRC.**
2. ~~Manual GOV.UK checks~~ **Done** (EXP-023; 9/9 VALID).
3. ~~Entity matching~~ **Done** under D-027 (2 MATCH, 4 AMBIGUOUS, 3 MISMATCH). ~~Pending: confirm that the rule was applied exactly (§4a).~~ Rule application confirmed for all nine records (§4a).
4. ~~Report the verified and matched counts~~ **Done** (§4a), as observed proportions in the verified candidate set, not population rates.
5. Use the observed rates, such as the session wall time and outcome shares, as inputs to Part 3 economics (docs/06, not yet written), with assumptions labelled.
6. Complete the privacy review (D-010) before publishing any output from this run.
