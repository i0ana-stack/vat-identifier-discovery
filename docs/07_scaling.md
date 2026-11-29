# 07 — Scaling and operational feasibility

**Status 2026-11-24.** A first version for Part 3 of the assignment ("what breaks first, what you'd monitor").
- It is grounded in EXP-020, EXP-022 and EXP-023, and in the operational lessons from those runs.
- Figures and extrapolations are in docs/06. **Nothing here is a production forecast**, and no precision, recall, false-positive rate or prevalence is claimed.

## 1. Stages [ASSESSMENT]

| Stage | Scale | What changes from the PoC |
|---|---|---|
| PoC (done) | 400 companies, one Colab session, 6 workers, £0 | Baseline: 0.71 s per company of processing-loop wall time (docs/06 §3) |
| Customer pilot | 40,000 suppliers (the brief) | Needs automated verification (HMRC API, under its terms), a review queue, finalisation that cannot silently fail, and a proper run store |
| National | About 4.2M companies (UK frame) | Distributed crawling with politeness controls; a better discovery source (search API, bulk corpus or commercial data; docs/06 §6); a labelled audit sample to measure accuracy |
| Maintained dataset | Ongoing | Refresh cycles, drift monitoring, deregistration handling and provenance retention |

## 2. Bottlenecks: what is likely to break first (ranked by PoC evidence)
1. **Discovery coverage.**
   - 307 of 400 companies (77%) ended with no resolving domain or no associated site (EXP-022).
   - Name-guessing domains is the weakest link.
   - More compute does not fix this; a different discovery source would.
2. **Attribution quality.**
   - All 9 candidates were HMRC-valid, but only **2/9** were strict name-and-postcode matches (EXP-023).
   - At scale this becomes the main accuracy and cost problem, through the review queue and the risk of wrong numbers.
3. **Manual validation.**
   - The GOV.UK checker is manual (D-003). The illustrative frame-scale queue is about 71,000 candidate companies (docs/06 §4), which makes manual checking infeasible.
   - Production needs API access under HMRC terms and rate limits (not yet reviewed).
4. **Crawl throughput and politeness.**
   - 54 of 400 companies were blocked under the robots.txt policy.
   - Per-host delays, timeouts and host blocking set the pace more than CPU does.
   - Proxies are **not** a remedy for blocking.
5. **Legal and compliance controls.**
   - Site terms of use go beyond robots.txt.
   - GDPR applies to sole-trader data.
   - Commercial reuse of public data needs checking.
   - docs/08 is not written.
6. **Monitoring and data freshness.**
   - VAT registrations and websites change, and a GOV.UK check is a point-in-time result.
   - Without refresh, accuracy decays silently.

## 3. Operational requirements

**Monitoring signals**
- **Outcome mix per run and per stratum.** Drift in `NO_DOMAIN_RESOLVED` or `BLOCKED_BY_ROBOTS` signals a source or network change.
- **Fetch error rate, and how often robots.txt is unreachable.**
- **Candidate rate**, and the share of candidates on sites with NONE or WEAK association evidence.
- **Verification invalid rate, and the attribution class mix** (MATCH, AMBIGUOUS, MISMATCH).
- **Per-company attempt invariant:** attempts should equal domains generated, or the position of the STRONG domain (EXP-020 addendum).
- **Run completeness:** the manifest status must reach `complete` (EXP-022 shows why).

**Refresh**
- Re-crawl and re-verify on a cadence still to be decided [NEEDS MEASUREMENT of drift].
- Re-verify a number before delivery when its last check is older than an agreed age.
- Treat deregistration as an expected event, not an error.

**Provenance** (already captured per candidate in the PoC schema): source URL, fetch time, page SHA-256, redacted context, extraction method, evidence grade, verification tier, code version and run manifest. Add to it: HMRC check time and result, and the attribution class with its reason (as in the EXP-023 register).

**Checkpoint and recovery (lessons from the PoC)**
- **Checkpointing worked.** EXP-022 checkpointed all 400 companies.
- **Finalisation is an unexplained failure point.** The results step did not complete and the manifest stayed `running`. Recovery needed a separate read-only reconstruction (D-029).
- **Production should have:**
  - atomic finalisation;
  - an automatic completeness check that alerts on `running` runs;
  - reconstruction from the checkpoint as a standard, tested path.
- **Dependency preflight.** The failed EXP-022 attempt (missing `protego`) shows that dependencies must be verified before any work starts. How that attempt reached processing despite the test check is an **open execution-control question** (EXP-022 correction).

**Error handling.** These are already in place:
- per-domain exception isolation;
- `PIPELINE_ERROR` instead of a silent "nothing found";
- fetch errors recorded per attempt;
- no outcome without a reason code.

At scale, add retries with backoff (bounded and polite) and dead-letter queues for persistent failures.

**Human review**
- **Queue:** AMBIGUOUS and MISMATCH cases go to review, with the reason recorded (D-027 rule).
- **Audit:** a random audit sample of MATCH cases, plus a sample of "not found" cases, gives measured accuracy over time. Without it, precision and recall stay unmeasurable.
- **Privacy:** registrations that may belong to sole traders are personal data (D-010, D-015).

## 4. Concurrency notes [ASSESSMENT]
- The PoC capped workers at 6 and used a 1 s per-host delay. Raising concurrency mostly spreads requests across *different* hosts. The limits then come from DNS resolution, outbound bandwidth, robots.txt overhead and aggregate politeness.
- Linear scaling (docs/06 §4) assumes none of these bind. That assumption is untested beyond 20 and 400 companies.

## 5. By country [ASSESSMENT]
- **UK (tested):** coverage and attribution are the binding constraints, not crawl compute.
- **Germany (partial):** the §5 DDG duty may help discovery, but public verification may not support name and address attribution (docs/09 Q1). The bottleneck may move from discovery to attribution.
- **Norway (preliminary, untested):** if the public VAT indicator is reliable and current, the pipeline becomes register ingestion plus change monitoring. Bottlenecks would be entity-type coverage, joint registrations and sub-entities (docs/09 §9.5), not crawling.

## 6. Remaining gaps
- No load test beyond 400 companies.
- No production verification route reviewed (HMRC API terms).
- No drift or freshness measurement.
- docs/08 (legal, governance and risk) is not written.
- The cause of the EXP-022 finalisation failure is unexplained.
