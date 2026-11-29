# E13: Manual search audit protocol

> **Status update 2026-11-23 (supersedes the "Status" line below; the protocol text is unchanged):** this audit was **closed with reduced scope** (D-026). Only 3 of the 20 pilot companies (UK0001–UK0003) were reviewed, **after** the pipeline results had been seen. That breaks step 1, so the review is post hoc and not blind. The other 17 pilot companies and the 10 further companies are **NOT MANUALLY AUDITED**. The review is exploratory and qualitative and supports no recall, false-negative rate or precision figure. Record: EXP-021 in `docs/04_experiment_log.md` and `data/manual_audit/e13_exploratory_review_2026-11-23.csv`. The sheet named below, `data/results/e13_manual_audit_sheet.csv`, was not modified (see EXP-021 for its state).

**Approved:** D-009, subject to time. **Status:** sheet ready (`data/results/e13_manual_audit_sheet.csv`, 30 companies).

## Purpose (and what it is *not*)
This is an **exploratory audit** of where the £0 automated pipeline misses websites or VAT numbers that a person with a normal search engine can find. It is **not** a statistically valid recall estimate:
- n = 30.
- A single searcher.
- The searcher is not independent of the project.

Results will be reported as "in X of 30 audited companies…", never as coverage or recall.

## Which companies
The first 7/7/8/8 companies per stratum in `sample_key` order. That is 30 companies, which include **all 20 pilot companies**, so those 20 are seen by both the pipeline and a human. The selection was fixed before any results existed.

## Procedure, per company (time cap: 4 minutes)
1. **Do the audit before looking at the Notebook 02 output for that company**, to avoid anchoring.
2. Use your normal browser and search engine, as an ordinary user. No automation tools or extensions that scrape.
3. **Query 1:** `"<company name>" <post town>`. **Query 2** (if needed): `"<company number>"`. The company number often appears on the company's own site and on directories.
4. Review at most the first 10 results per query. Record how many you reviewed.
5. **Website:** if you find a candidate site, open its footer, contact, terms or privacy pages and grade the **company-domain association evidence**. This means how strongly the site is linked to *this* company. It does **not** prove that the company owns or controls the domain:
   - STRONG: the company number **and** the registered (or a previous) company name are shown, and the site shows no other company number.
   - MEDIUM: the company number without the registered name, **or** the name plus the registered postcode, **or** a group site listing several company numbers.
   - WEAK: the name only, **or** the site states a *different* company number.
   - NONE: nothing links the site to the company.

   Same scale as the pipeline (D-017), so the two can be compared.
6. **VAT number:** look in the footer, contact, terms, privacy, invoice or checkout pages. Record it **exactly as shown** and the **exact URL**.
7. **Source type:** OWN_SITE, DIRECTORY (a third-party company-information site), PUBLIC_RECORD (e.g. a council or procurement document), or OTHER.
8. **If nothing was found**, give a reason: NO_WEBSITE_FOUND, WEBSITE_NO_VAT, AMBIGUOUS_COMPANY (several firms with that name), TIME_CAP, or OTHER (explain).

## Privacy and data handling (D-010)
- Do **not** record names of people, personal phone numbers, personal emails or home addresses.
- If a "website" is a personal social-media profile, record only `SOCIAL_PROFILE` as the source, not the URL.
- A VAT number found here is a **candidate**. It goes through the same manual GOV.UK check as any other, and is never counted as verified on its own.

## Time management
- Do the 20 pilot companies first: about 1–1.3 h at most.
- Do the remaining 10 only if the core work (Notebook 02 and the GOV.UK checks) is on schedule.
