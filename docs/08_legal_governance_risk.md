# 08 — Legal, governance and risk (DRAFT, not legal advice)

**Status 2026-11-24: 🟡 DRAFT.**
- This is a governance and risk analysis by the project team. **It is not legal advice.**
- **No qualified legal or data-protection review has been carried out.** Nothing here states that the project is compliant with UK GDPR, the Data Protection Act 2018 or any other law. Nothing here states that the uses described are lawful.
- **Actual PoC spend: £0** (D-002).

**Labels**
- **[IMPLEMENTED]:** a verified fact about the project, from code, decisions (D-…) or experiments (EXP-…).
- **[SOURCE]:** a finding from a legal or official source **already cited** in the project.
- **[ASSESSMENT]:** TL analysis; not a legal conclusion.
- **[OPEN]:** an unresolved question.
- **[QUALIFIED REVIEW]:** needs a qualified lawyer or data-protection professional.
- **[MISSING SOURCE]:** a source that must be added before any statement relies on it.

---

## 1. Source access and permissions

### 1.1 Crawler safeguards implemented in the PoC [IMPLEMENTED]
- **Identifying user agent:** `vatdisc-research/0.1 (educational proof of concept; low volume; respects robots.txt)` (`src/vatdisc/discover_web.py`).
- **robots.txt per RFC 9309 (D-020):**
  - 2xx: rules parsed with Protego (longest match);
  - 4xx, including 401/403: robots.txt is unavailable and fetching is permitted, recorded as such and **never** as "allowed by rules";
  - 5xx, 429 or network failure: complete disallow;
  - every redirect target is checked against its own robots.txt, and there is no http fallback after a block.
- **Politeness and limits:**
  - 1 s per-host delay, also applied to robots.txt requests;
  - 10 s timeout and a 2 MB size cap;
  - at most 5 redirects;
  - at most 6 fetched domains per company and the homepage plus 5 legal pages per domain;
  - no retries in the PoC;
  - at most 6 worker threads.
- **Logging:** each attempt records the robots status and basis. Companies excluded from fetching get the outcome `BLOCKED_BY_ROBOTS`, never "nothing found". EXP-022 had 54 such companies.
- **No search-engine automation (D-008).** DuckDuckGo's terms forbid automated queries, Google's Custom Search JSON API is closed to new customers, and Brave's needs a card (EXP-007) [SOURCE: docs/00 Sources].

### 1.2 What robots.txt compliance does and does not establish [ASSESSMENT]
- robots.txt is a **technical convention** (RFC 9309) for crawler access preferences. Following it shows **good-faith crawler behaviour**.
- **It does not establish that crawling, storing or reusing the content is lawful or permitted.** A site's **terms of use** may restrict automated access or reuse even where robots.txt allows it.
- **Copyright and database rights** may protect content and compilations. Laws on unauthorised access may also be relevant.
- None of these has been reviewed for this project [QUALIFIED REVIEW].
- **Sources missing** [MISSING SOURCE]:
  - the RFC 9309 text (cited by number only);
  - the UK copyright and database-right provisions;
  - the Computer Misuse Act 1990 (named in docs/00 §G, not cited).

### 1.3 Sources used or considered

| Source | How used | Permission or terms basis known to the project | Status |
|---|---|---|---|
| **Companies House bulk data** | Sampling frame (EXP-001, EXP-004) | Open Government Licence v3.0, stated in the README | OGL text not cited [MISSING SOURCE]; reuse conditions (attribution) to confirm |
| **Wikidata** | Website lookup (0 entries for the sample, EXP-020) | CC0, stated in the README | Licence page not cited [MISSING SOURCE] |
| **Company websites** | Discovery of VAT candidates (EXP-022) | robots.txt followed (D-020). **Site terms of use not reviewed** | [OPEN] / [QUALIFIED REVIEW] |
| **Search engines** | **Not used** (D-008) | DuckDuckGo terms forbid automation; Google CSE closed; Brave needs a card [SOURCE] | Dead end, documented |
| **Common Crawl** | **Not used** (E8 not run) | Index is rate-limited [SOURCE]; its terms of use not cited | [MISSING SOURCE] before any use |
| **Third-party or commercial data** | **Not used** (E9 not run) | — | Any future use needs licence **and resale** terms [OPEN] |
| **GOV.UK VAT checker** | 9 manual checks (EXP-023) | Used manually only (D-003) | Service terms not cited [MISSING SOURCE] |

**Public availability does not mean unrestricted reuse.** That applies to every row above [ASSESSMENT].

### 1.4 UK disclosure provisions relevant to website evidence (verified by Veronica on 2026-11-24 against legislation.gov.uk; interpretation is subject to professional review)
Two provisions with **different scope** must not be conflated:

| Provision | What it requires (as checked) | Scope | VAT number? |
|---|---|---|---|
| **Regulation 25, Company, Limited Liability Partnership and Business (Names and Trading Disclosures) Regulations 2015 (SI 2015/17)** | Company websites must disclose specified company information, including the **registered name**, **company registration number** and **registered office address** | Company websites | **No.** It imposes **no** VAT-number disclosure requirement |
| **Regulation 6(1)(g), Electronic Commerce (EC Directive) Regulations 2002 (SI 2002/2013)** | Where a person providing an **information society service** undertakes an **activity subject to VAT**, the relevant **VAT identification number** must be made easily, directly and permanently accessible | Providers of information society services, **only** where they undertake a VAT-able activity | **Yes, but only within that scope** |

**What this means for the project [ASSESSMENT; QUALIFIED REVIEW]:**
- **Regulation 25 supports association evidence.** It is the basis for treating a company name and number on a site as company–domain association evidence (D-017). It is **not** a source of VAT numbers.
- **Regulation 6(1)(g) is the provision that bears directly on VAT numbers on websites.** But it does **not** mean every UK company, or every company website, must display a VAT number:
  - it applies only to information-society-service providers undertaking VAT-able activity;
  - a company may not be VAT-registered at all;
  - whether a particular website falls in scope is a legal question.
- **Compliance on real websites has not been measured.** EXP-022 found a checksum-valid candidate on an associated site for 6 of the 36 companies with an associated site. That is descriptive only, not a compliance rate.
- **A missing VAT number on a site is not evidence that a company is unregistered**, nor that a duty was breached.
- **To confirm by qualified review:** what "information society service" and the other scope conditions mean in practice, and how far the provision applies to typical company websites.

Sources:
- SI 2015/17 reg. 25: https://www.legislation.gov.uk/uksi/2015/17/regulation/25
- SI 2002/2013 reg. 6: https://www.legislation.gov.uk/uksi/2002/2013/regulation/6

## 2. Personal data and privacy

### 2.1 What the pipeline collects and stores [IMPLEMENTED]
- **Sample file** (`data/sample/uk_sample_v1.csv`): Companies House fields, including the registered address lines.
  - The privacy checklist notes that micro-company registered offices are sometimes a director's home, and recommends publishing only number, name, town, postcode and strata fields.
  - *(Publication copy, 2026-11-26)* The sample file is **kept privately and is not included** in the publication package. No sanitised copy of it has been made.
- **Domain attempts:** domain, URL, HTTP status, robots fields, evidence grade and association signals (company numbers seen, name and postcode matches).
- **VAT candidates:** URL, fetch time, page SHA-256, the raw and normalised VAT number, and a **short context snippet** around the match.
  - Emails and UK-style phone numbers in snippets are auto-redacted (D-016).
  - **Names of people are not redacted.**
- **No raw HTML is stored** (D-010). The checkpoint (`checkpoint_companies.jsonl`) contains the same attempt and candidate fields per company.
- **Verification register** (EXP-023): the HMRC registered **name, town and postcode** only, never the full address (D-015).

### 2.2 Could this include personal data? [ASSESSMENT; QUALIFIED REVIEW]
- **Sole traders and partnerships:** a VAT registration in the name of an individual relates to an identifiable person. Its name, town and postcode are likely personal data under UK GDPR.
  - In EXP-023, the MISMATCH and AMBIGUOUS registrations may belong to other businesses, possibly sole traders. That is why the privacy checklist requires redaction or aggregation before publication.
- **Directors' home addresses** used as registered offices (sample file).
- **Context snippets** may contain names of people (redaction covers only emails and phones).
- **Company contact details** (generic emails, phones) are redacted in snippets. Whether other contact data counts as personal data depends on the case.
- **Legal sources missing:** UK GDPR and the Data Protection Act 2018 are not cited anywhere in the project [MISSING SOURCE]. **No lawful basis, purpose statement or DPIA has been prepared** [OPEN].

### 2.3 Minimisation, retention, access and deletion
- **In place [IMPLEMENTED]:**
  - no raw HTML (D-010);
  - redacted snippets (D-016);
  - HMRC name, town and postcode only (D-015);
  - bulk Companies House data and full-population Parquet files excluded from Git (`.gitignore`);
  - a pre-publication privacy checklist (`docs/privacy_review_checklist.md`, **not yet completed**).
- **Not in place [OPEN]:**
  - **Retention:** no retention period has been defined for the checkpoints, the derived files or the register.
  - **Access controls:** the data sits in a personal Google Drive.
  - **Deletion:** no procedure exists for requests to delete or correct data.
  - **Repository:** ~~run folders, the derived reconstruction and the verification files are **not** excluded by `.gitignore`.~~ *(Publication copy, 2026-11-26)* The publication package is built from an explicit allowlist. Run folders, derived data, verification records, raw evidence, the original sample file and the manual-audit record are **not included**, and its `.gitignore` lists them (`PUBLICATION_MANIFEST.md`). Retention, access controls and deletion procedures above are still **not in place**.

## 3. VAT validation restrictions
- **PoC verification [IMPLEMENTED]:** all **9** distinct candidate numbers were checked **manually** on the GOV.UK "Check a UK VAT number" service on 2026-11-24, one lookup each, with no automation (EXP-023; D-003). **9/9 VALID.**
- **Rule [IMPLEMENTED; D-003]:** the GOV.UK checker is **never automated or scraped**. No script, batch tool or third-party scraper was used.
- **Production verification [OPEN]:**
  - HMRC's VAT API v2.0 needs application credentials, and production approval can take up to 10 working days [SOURCE: docs/00 Sources; EXP-006, EXP-015].
  - **The API's terms of use, rate limits and permitted purposes, including use in a dataset offered for sale, have not been investigated** [MISSING SOURCE; QUALIFIED REVIEW].
  - The project created no HMRC account and no credentials (C3).
- **Purpose limitation [ASSESSMENT]:** HMRC check results were recorded for evaluation only, not as a dataset for resale (privacy checklist).

## 4. Entity attribution and downstream risk
- **Validity is not attribution [IMPLEMENTED evidence].** In EXP-023, 9/9 numbers were HMRC-valid but only **2/9** matched the target company on both name and postcode. 4 were AMBIGUOUS and 3 MISMATCH. These are observed proportions, not population rates (D-027).
- **A checksum-valid number is not evidence of ownership.** The checksum filters random strings (EXP-005), but any real VAT number passes it.
- **Website evidence is association, not ownership (D-017).** A site can show a parent's, a group member's, a reseller's or an agency's number. Copied or stale text is possible.
- **Specific risks (some observed in the PoC):**
  - **Group companies and shared websites:** one site, several entities.
  - **Conflicting company numbers:** EXP-021 found a site naming a different, possibly dissolved company.
  - **Redirects:** content may come from another origin. Each redirect target's robots.txt is checked (D-020), but attribution can still drift.
  - **Stale pages:** an old VAT number, or a number after deregistration.
  - **VAT groups:** registration under a representative member. There is no separate class under D-027.
- **Downstream harm [ASSESSMENT].** A valid number attached to the wrong company is **invisible** to the customer and corrupts invoice matching. The brief makes the same point. Wrong numbers cost more than missing ones.
- **Controls:**
  - evidence grades (STRONG, MEDIUM, WEAK, NONE);
  - verification tiers;
  - the D-027 attribution classes;
  - **human review of every AMBIGUOUS and MISMATCH case** before any delivery;
  - never counting ambiguous cases as correct.

## 5. Country-specific issues (Germany and Norway are desk research only; neither has a PoC)
- **UK (tested):**
  - Companies House data under the OGL is the frame.
  - **Website evidence (§1.4):**
    - SI 2015/17 reg. 25 requires company websites to disclose the registered name, registration number and registered office address. **It does not require a VAT number** [SOURCE, verified 2026-11-24].
    - VAT-number disclosure on websites comes from **reg. 6(1)(g) of the 2002 e-commerce regulations**, which applies only to information-society-service providers undertaking a VAT-able activity [SOURCE, verified 2026-11-24]. Not every company website is in scope; the scope needs qualified review.
  - Verification via the GOV.UK checker, manual only.
- **Germany (partial; docs/09 §1–§8):**
  - The USt-IdNr. is distinct from the Steuernummer and the W-IdNr. **Confusing them is a data-quality and attribution risk.**
  - §5(1) no. 6 DDG requires disclosure of the USt-IdNr. or W-IdNr. **when held** [SOURCE, docs/09].
  - The BZSt confirmation routes are restricted. §18e Nr. 3 is limited to qualifying electronic-interface operators and **is not available to this project** [SOURCE, docs/09].
  - What VIES returns for German numbers is open.
- **Norway (preliminary, untested; docs/09 §9):**
  - The **public** API exposes a VAT-registration **indicator**. The underlying **VAT Register is restricted**: authenticated business, API key and approval needed [SOURCE, docs/09].
  - Whether sole proprietorships appear in the public data, making that data personal, is **open**.
  - The NLOD licence and its commercial-reuse conditions are not re-checked [OPEN].

## 6. Risk register (TL assessment; likelihood and impact are qualitative: Low / Medium / High)

| # | Risk | Likelihood | Impact | Existing mitigation | Residual risk | Action required |
|---|---|---|---|---|---|---|
| R1 | **False attribution:** a valid VAT number attached to the wrong company | **High** (EXP-023: only 2/9 strict matches) | **High** (invisible error in the customer's joins) | Evidence grades (D-017); D-027 classes; ambiguous cases never counted as correct | **High** | Mandatory human review of AMBIGUOUS and MISMATCH; a labelled audit sample to measure accuracy at scale; deliver confidence and provenance with each record |
| R2 | **Personal data** processed or published without a basis (sole traders, home addresses, names in snippets) | Medium | High | D-010, D-015, D-016; privacy checklist | Medium | Complete the privacy checklist; a DPIA and lawful-basis assessment [QUALIFIED REVIEW]; redact or aggregate the register's non-MATCH names |
| R3 | **Unlawful or restricted access or reuse:** site terms, database rights, search-engine terms | Medium | High | robots.txt per RFC 9309; no search automation; low volume; identifying user agent | Medium | Terms-of-use and database-right review [QUALIFIED REVIEW]; a source-permission register per source |
| R4 | **Restricted verification services misused:** automating GOV.UK; using restricted routes for which the project is not eligible | Low (rule in place) | High | D-003; C2; docs/09 records the BZSt and Altinn restrictions | Low | Keep the rule; review HMRC API terms before production |
| R5 | **Source changes:** website structure, API deprecation (as with HMRC v1.0), robots changes | High | Medium | Version-pinned code; per-attempt logging; outcome-mix monitoring (docs/07) | Medium | Drift alerts; periodic source re-validation |
| R6 | **Stale data:** deregistered numbers, old pages | High | Medium–High | Point-in-time HMRC checks with timestamps | Medium–High | Re-verification cadence; record check dates; expiry rules |
| R7 | **Identifier confusion:** EORI vs VRN; Steuernummer and W-IdNr. vs USt-IdNr.; company vs VAT numbers | Medium | High | UK: checksum and context extraction; EORI never treated as VAT confirmation | Medium (DE not implemented) | Country-specific extraction rules (docs/09 §5) before any German use |
| R8 | **Service blocking or overload of sites** | Medium | Medium | Per-host delay; robots; caps; no proxies for evasion | Low–Medium | Rate monitoring; honour blocks; **add** a contact channel to the user agent (none at present) |
| R9 | **Operational failure:** an incomplete or unfinalised run; dependency errors | **Observed** (EXP-022 not finalised; failed `protego` attempt) | Medium | Checkpointing; read-only reconstruction (D-029); version guards | Medium | Atomic finalisation; dependency preflight; an alert on `running` manifests; resolve the open execution-control question |
| R10 | **Publishing sensitive files** (run folders, derived data, the register) | Medium | High | Privacy checklist; ~~`.gitignore` covers raw and bulk data only~~ *(2026-11-26)* publication package built from an allowlist that excludes run, derived, verification and raw data (`PUBLICATION_MANIFEST.md`); D-010 still open | Medium | Exclude or review run, derived and verification folders before any public push |

## 7. Production gates (to be met before any production use)
1. **Legal review [QUALIFIED REVIEW]:**
   - terms of use for automated access and reuse, for every source;
   - copyright and database rights;
   - laws on unauthorised access;
   - commercial reuse and resale of derived VAT data.
2. **Data protection [QUALIFIED REVIEW]:**
   - lawful basis and purpose;
   - a DPIA covering sole-trader data;
   - transparency obligations;
   - retention periods;
   - deletion and rectification handling;
   - access controls.
3. **Verification arrangements:** review the HMRC API terms, rate limits and permitted purposes. Never automate the GOV.UK web checker.
4. **Source-permission register:** for each source, record its licence and terms, the evidence date and who approved its use.
5. **Security:**
   - credentials in a secrets manager (never in code or notebooks);
   - access-controlled storage;
   - audit logging;
   - scraped text treated as untrusted input.
6. **Accuracy controls:**
   - human review of every non-MATCH case;
   - a labelled audit sample with a stated accuracy target;
   - provenance and confidence delivered with every record.
7. **Operational readiness:**
   - atomic run finalisation and completeness alerts;
   - dependency preflight;
   - monitoring and refresh cadence (docs/07).
8. **Country-specific:** no German or Norwegian processing until the open questions in docs/09 are resolved and a test has been run.

## 8. Sources still needed (none invented here)
- **UK GDPR** and the **Data Protection Act 2018**: official texts or ICO guidance.
- The **Computer Misuse Act 1990**; the **Copyright and Rights in Databases Regulations 1997**.
- **RFC 9309** (a full citation).
- The **Open Government Licence v3.0** and **Wikidata licence** pages.
- **GOV.UK "Check a UK VAT number"** service terms; **HMRC Developer Hub terms of use** for the VAT API.
- **Common Crawl** terms of use (if used).
- The **NLOD** licence (re-check) and the Brønnøysund API terms.
- ~~Confirmation of the UK e-commerce VAT-number disclosure duty (2002 regulations, reg. 6(1)(g); cited, not yet confirmed).~~ **Verified 2026-11-24** (§1.4). What remains open is the **interpretation of its scope**, which needs qualified review (§9).

## 9. Questions for qualified review
1. Is processing website-derived VAT data for a **commercial dataset** lawful under UK GDPR where sole traders are involved? On what lawful basis, and with what transparency obligations?
2. Do typical website terms of use, or database rights, restrict extracting and reselling VAT numbers found on company websites?
3. Do the HMRC VAT API terms permit verification for a dataset offered for sale, and at what volumes?
4. What retention and deletion obligations apply to the checkpoints, snippets and verification records?
5. For the UK: how does reg. 6(1)(g) of the 2002 e-commerce regulations apply to typical company websites (the meaning of "information society service" and of a VAT-able activity), and what follows for website-based discovery?
6. For Germany and Norway: do the reuse conditions on German websites (§5 DDG disclosures) and Norwegian open data (NLOD) permit commercial resale of derived VAT identifiers?
