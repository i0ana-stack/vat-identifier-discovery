# 05 — Sampling Design

**Status:** APPROVED WITH CORRECTIONS by Veronica (D-004, 2026-11-20). The four corrections are applied below and in Notebook 01. Executed in the TL workspace (EXP-004, EXP-008, EXP-009). **Independent reproduction in Veronica's Colab is still pending.** *(Status 2026-11-23: done. The Colab run of Notebook 01 matched the fingerprint, as reported by Veronica; EXP-004.)*

## 1. Three different "populations"
They must not be confused:

| Concept | Size | What it is |
|---|---|---|
| **Wider population of interest** | unknown | All businesses that could be suppliers to a UK manufacturer: companies, LLPs, **sole traders, partnerships**, and overseas firms with UK VAT registrations |
| **Sampling frame (N)** | **4,212,539** | Companies House companies meeting the frame rules below |
| **Covered frame (N_c)** | **4,211,760** | The frame minus the 779 companies with zero selection probability (§4) |

**The estimates describe the covered frame.** Statements about the full frame come with bounds (§4). Statements about the wider supplier population are **not supported by this sample**. In particular, sole traders and partnerships, a large part of the ~2.18M VAT registrations, are not in Companies House at all.

## 2. Frame rules (Companies House snapshot 2026-11-01)
| Rule | Why |
|---|---|
| `company_status = 'Active'` | Excludes liquidation, administration and proposed strike-off: poor suppliers whose VAT status is in flux |
| Private Ltd, PLC, LLP | The legal forms of trading suppliers. Charities, guarantee companies, LPs and overseas entities are excluded. |
| Accounts category ≠ DORMANT; primary SIC ≠ 99999 | A dormant company does not trade |
| Primary SIC ≠ 98000 (residents' property management) | Overwhelmingly non-trading flat-management companies |
| Postcode present | Needed for entity matching against HMRC's registered address |

## 3. Strata (size proxy = Companies House accounts category)
| Stratum | Accounts categories | N_h | n_h | Weight N_h/n_h | W_h = N_h/N_c |
|---|---|---|---|---|---|
| S1 no accounts yet | NO ACCOUNTS FILED (98% incorporated 2025–26) | 1,129,631 | 100 | 11,296.31 | 0.2682 |
| S2 micro | MICRO ENTITY | 1,591,862 | 100 | 15,918.62 | 0.3780 |
| S3 small | SMALL, TOTAL EXEMPTION FULL/SMALL, UNAUDITED ABRIDGED, PARTIAL EXEMPTION | 1,358,986 | 100 | 13,589.86 | 0.3227 |
| S4 larger or subsidiary | FULL, GROUP, MEDIUM, AUDITED ABRIDGED, AUDIT/FILING EXEMPTION SUBSIDIARY | 131,281 | 100 | 1,312.81 | 0.0312 |
| **Covered frame** | | **4,211,760** | **400** | | 1.0000 |

### Why accounts category is only a proxy for size
1. **It records a filing choice, not a measurement.** "Micro" and "small" accounts depend on thresholds the company *chooses* to use. A company eligible for micro accounts may file fuller ones.
2. **Subsidiaries break the link.** An audit-exempt subsidiary (in S4) can be tiny or part of a very large group.
3. **S1 is defined by age, not size.** "No accounts filed yet" mostly means incorporated in 2025–26. It mixes start-ups of every size.
4. **There is no turnover or employee data in Companies House**, so the proxy cannot be validated within this project. VAT registration itself is turnover-driven: compulsory above the registration threshold. That is exactly why a size proxy matters, and why its weakness matters.

## 4. The 779 companies outside the strata (`OTHER`), correction 1
- **Who they are [RUN]:**
  - All 779 have accounts category **"ACCOUNTS TYPE NOT AVAILABLE"**: 757 private limited companies and 22 PLCs.
  - All were incorporated between **1869 and 2000**.
  - These look like old records whose accounts type is not populated in the bulk product.
- **Why they are not in S1–S4:** the category carries no size information, so there is no defensible stratum to put them in.
- **How they are treated:**
  - They remain **in the frame count** (N = 4,212,539) and are **not silently dropped**.
  - They had **zero probability of selection**, so they are a documented **under-coverage** of 0.0185% of the frame.
- **Effect on estimates:** for any proportion p̂ estimated on the covered frame, the full-frame value is bounded by
  - lower = p̂·N_c/N (all 779 lack the outcome)
  - upper = (p̂·N_c + 779)/N (all 779 have it)

  The interval is at most 0.02 percentage points wide, which is negligible, but it is reported rather than assumed away. Implemented in `vatdisc.estimate.stratified_proportion(…, uncovered=779)`.

## 5. Selection and reproducibility, correction 4
- Within each stratum, companies are ordered by `md5('veridion-vat-2026' ‖ company_number)` and the first 100 are taken.
- **Fixed seed:** `veridion-vat-2026`.
- **Fingerprint:** SHA-256 of the sorted company numbers = `b9306ff540e47e41eb24cb196429c2c23d9f8237e219739e9fa47637fd065906`.
- **Input lineage:** the SHA-256 of all 7 ZIPs is in `data/sample/sample_manifest.json`.
- **Status:** reproduced across three executions in the TL workspace, including after Revision 2. **Must be reproduced in Veronica's Colab** (Notebook 01 §9 prints `MATCH`/`MISMATCH`). *(Status 2026-11-23: reproduced, `MATCH`, as reported by Veronica; EXP-004.)*
- The sample was drawn **before any VAT discovery**.

## 6. Estimation, correction 2
- **Unweighted rates** describe the 400 sampled companies only.
- **Overall (weighted) estimate**, the stratified estimator: p̂_st = Σ_h W_h · p̂_h.
- **Variance:** Var(p̂_st) = Σ_h W_h² · (1 − n_h/N_h) · p̂_h(1 − p̂_h)/(n_h − 1). The finite population correction is ≈ 1 here.
- **95% interval:** p̂_st ± 1.96·√Var. Per-stratum intervals use **Wilson**, which stays sensible when p̂_h is near 0, as VAT hit rates may be in S1.

**What precision to expect (EXP-009) [RUN].** The reported interval will be computed from the observed p̂_h. The no-data benchmarks are:

| Scenario | 95% half-width (overall, weighted) |
|---|---|
| Worst case, all p_h = 0.5 | **±5.57 pp** |
| All p_h = 0.30 | ±5.11 pp |
| All p_h = 0.20 | ±4.46 pp |
| All p_h = 0.10 | ±3.34 pp |
| All p_h = 0.05 | ±2.43 pp |

- **Design effect** (Kish, from unequal weights) = **1.28**, giving an **effective sample size of about 313** of 400.
- **Correction to an earlier claim:** the audit draft said "about ±5pp overall". The calculation gives **±5.6 pp** in the worst case, so the earlier statement is withdrawn.
- **The false-positive rate** is estimated on *verified candidates* only, a much smaller n, and is reported with a Wilson interval and the exact count.

## 7. Representativeness (EXP-004)
- The weighted sample tracks the frame on jurisdiction, SIC section and age band within sampling error (`data/sample/representativeness_*.csv`).
- The unweighted sample over-represents S4, and hence holding companies (SIC section K: 8.8% vs 4.6%). This is intended, and the weights correct for it.
- Section J (information and communication) is somewhat under-represented: 6.9% weighted vs 9.3% in the frame. That is plausible sampling noise at n = 400.

## 8. Sub-samples (D-009, D-013)
- **Pilot:** 20 companies, the first 5 per stratum in hash order.
- **Manual audit (E13):** 30 companies, the first 7/7/8/8 per stratum. It includes all 20 pilot companies. *(Status 2026-11-23: as designed. In practice only 3 pilot companies were reviewed, post hoc (D-026, EXP-021).)*
- Both are fixed before any results exist (`vatdisc.sample.pilot_and_audit_subsets`). Neither is used for population estimates.

## 9. Known limitations
1. The frame excludes sole traders and partnerships (§1).
2. A real supplier book is not a random draw of companies. Results are therefore reported **per stratum**, so a customer can re-weight to their own mix.
3. Accounts category is a weak size proxy (§3).
4. The 779 uncovered companies (§4).
5. Modest precision: n = 400, effective n ≈ 313.
