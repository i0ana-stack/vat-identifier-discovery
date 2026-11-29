# 03 — Source Inventory

**Status 2026-11-25: first version.**
- This doc compiles what the project already records about each source: experiments (EXP-…, `docs/04_experiment_log.md`), decisions (D-…, `docs/02_decision_log.md`) and the country research (`docs/09_international_DE_NO.md`).
- **No new research, access date, licence or permission is introduced here.** Where a licence, terms or reuse condition is not documented, it is marked **[TO CONFIRM]**.
- **Not legal advice.** No qualified legal or data-protection review has been carried out (`docs/08_legal_governance_risk.md`).
- Figures from Colab runs were reported by V (project owner). Where the TL has not inspected a file, that is stated.
- **VAT identifiers themselves are not reproduced here.** They are in the evidence files named below.

## Source types

| Type | Meaning in this project | Sources |
|---|---|---|
| **Official registry data** | Data published by a government register about registered entities | Companies House bulk data (§1); Brønnøysund Enhetsregisteret API (§5) |
| **Company-published website evidence** | What a company's own website says about itself (legal pages, Impressum) | UK company websites (§2); German company websites (§4) |
| **Third-party discovery sources** | Sources used only to *find* where to look; not evidence about the company | Wikidata; generated domain names checked by DNS (§2) |
| **Manual verification** | An authorised service checked by hand, one number at a time, never automated | GOV.UK "Check a UK VAT number" (§3); EU VIES (§4) |

**Three questions are kept separate throughout:**
1. **Discovery:** was a candidate number found?
2. **Verification:** does an authorised service say the number is valid?
3. **Attribution:** does the number belong to the intended legal entity?

**VAT validity does not prove company identity.** In the UK, 9 of 9 candidate numbers were HMRC-valid, but only 2 strictly matched the target company (EXP-023). In Germany, VIES confirmed validity but returned no holder name or address (EXP-024).

## Overview

| # | Source | Type | Role | Experiments | Status |
|---|---|---|---|---|---|
| 1 | Companies House bulk company data | Official registry | Population, sampling frame, entity attributes for matching | EXP-001, EXP-002, EXP-004, EXP-008, EXP-009 | Used; sample fixed and reproduced |
| 2 | UK company websites, found via Wikidata and generated domains | Company-published evidence; third-party discovery | VAT candidate discovery and company–domain association | EXP-011 to EXP-022 | Used; low yield (§2.2) |
| 3 | GOV.UK "Check a UK VAT number" (HMRC) | Manual verification | Validity, plus registered name and postcode for attribution | EXP-006, EXP-015 (API), EXP-023 (manual) | Used manually for 9 numbers |
| 4 | German company websites; EU VIES | Company-published evidence; manual verification | Germany comparison: discovery and validity | EXP-024 | Exploratory; Germany partial |
| 5 | Brønnøysund Register Centre, Enhetsregisteret API | Official registry | Norway comparison: register-first discovery | EXP-025 | Technical prototype; Norway preliminary |

---

## 1. UK Companies House bulk company data and the stratified sample

| Field | Record |
|---|---|
| **Provider** | Companies House (UK official company register) |
| **Type** | Official registry data |
| **Data obtained** | Seven ZIP archives, `BasicCompanyData-2026-11-01-part1_7` to `part7_7`. Together: 5,711,779 records, 55 columns, 0 duplicate company numbers. A **live-companies-only** snapshot: no dissolution dates (EXP-001, EXP-002). |
| **Contains VAT numbers?** | **No.** It contains no VAT numbers and no websites (docs/00 §C.1). It is the input population, never a VAT source. |
| **Role** | The sampling frame (4,212,539 companies; covered frame 4,211,760 after the 779 `OTHER` companies, D-011). Four strata by accounts category; a fixed 400-company stratified sample (D-004, D-005; `docs/05_sampling_design.md`). It also supplies registered names, previous names, company numbers and postcodes for website association (D-017) and HMRC attribution (D-027). |
| **Access method** | The seven archives were supplied as project input files. Ingested with DuckDB into Parquet (D-006; `notebooks/01_companies_house_ingest_and_sample.ipynb`). The download URL and download date are **not recorded** in the project docs [TO CONFIRM]. |
| **Project files** | `data/sample/uk_sample_v1.csv` (SHA256 `0e7e9f65cd585ad8b99b82d5f49125ab24e9fbd18c26da3cd08b3a28cb61a2df`; *kept privately and not included in the publication package, because it contains registered-office addresses*); `data/sample/sample_manifest.json` (holds the SHA256 of all seven ZIPs); `data/sample/frame_counts.csv`; `data/sample/representativeness_*.csv`. The bulk data and Parquet files are excluded from Git (`.gitignore`). |
| **Verification status** | The sample fingerprint (`b9306ff5…5906`) was reproduced in Colab (EXP-004, reported by V). The 4,212,539 frame is a project definition; its similarity to the brief's "~4.2 million" is noted, not claimed as the same definition. |
| **Limitations** | Excludes sole traders and partnerships, a large part of all VAT registrations (docs/05 §1). Accounts category is a weak size proxy (docs/05 §3). Live-only, so dissolved companies cannot be looked up (relevant to EXP-021). The 779 `OTHER` companies had zero selection probability (D-011). |
| **Licence** | Open Government Licence v3.0, as attributed in `README.md`. The OGL text itself is not cited in the project, and the attribution conditions are not checked [TO CONFIRM] (docs/08 §1.3). |
| **Privacy and publication** | The sample contains `addr_line1` and `addr_line2`; a micro company's registered office can be a director's home. A preliminary screening on 2026-11-25 found no emails or confirmed phone numbers. **Preliminary recommendation:** exclude address lines and the full postcode from any publication copy, with postcode options A–C still open (`docs/privacy_review_checklist.md` §3.1, §6). **This is not final clearance.** |

## 2. UK company websites and the discovery pipeline

### 2.1 Third-party discovery sources

| Source | Type | What it gave | Status |
|---|---|---|---|
| **Wikidata** (official-website property) | Third-party discovery source | **0 entries** for the 400 sample companies. The query completed without error (manifest: `entries=0`, `error=""`; EXP-020, checked by V) | Implemented; contributed nothing for this sample. Licence: CC0, as stated in `README.md`; the licence page is not cited [TO CONFIRM] (docs/08 §1.3) |
| **Generated domain names** | Discovery method, not a data source | Six name-slug variants × `.co.uk` / `.com` / `.uk` per company (D-014) | Every guess is logged as a domain attempt. EXP-022: 3,771 domain attempts for 400 companies, as reported from the reconstruction and not yet reviewed by the TL (docs/06 §2) |
| **DNS resolution** | Infrastructure | Whether a generated domain resolves | 171 of 400 companies had no resolving domain (EXP-022) |

### 2.2 Company-published website evidence

| Field | Record |
|---|---|
| **Provider** | Each company's own website, or a website that appears to belong to it |
| **Data obtained** | The homepage and up to 5 same-host legal pages (contact, terms, privacy, about, footer links) per domain, for up to 6 fetched domains per company (D-014). From them, the pipeline takes VAT candidates (regex plus the HMRC checksum, which is a filter, not verification; EXP-005) and association signals: company number, registered or previous name, postcode, and conflicting company numbers (D-017, D-023, D-025). |
| **Role** | The only £0 automated discovery route for UK VAT numbers (D-002, D-008). |
| **Access method** | `src/vatdisc/discover_web.py` (vatdisc 0.1.3), driven by `notebooks/02_discovery_pipeline.ipynb` (rev5):<br>• **robots.txt per RFC 9309 (D-020):** parsed with Protego; 4xx means fetching is permitted; 5xx, 429 or network failure means complete disallow; redirect targets are checked; no http fallback after a block;<br>• **politeness:** 1 s per-host delay; 10 s timeout; 2 MB cap; at most 5 redirects; no retries; at most 6 workers;<br>• **identifying user agent**, which has no contact channel (docs/08 §1.1). |
| **What is stored** | URLs, fetch times, page SHA256 hashes, outcome and robots fields, and short context snippets around candidates, with emails and phone numbers redacted (D-016). **No raw HTML is stored for the UK** (D-010). |
| **Results** | **Pilot run 4** (EXP-020, 20 companies): 0 candidates.<br>**Full run** (EXP-022, `run_20261123T215449Z`, 400 companies):<br>• outcomes 171 no domain resolved · 136 no associated site · 54 blocked by robots · 30 associated site without VAT · 6 candidate on an associated site · 3 candidate on a weak site;<br>• **9 companies with a checksum-valid candidate**;<br>• weighted candidate discovery yield ≈ 1.684% (approx. 95% CI 0.31–3.06%; docs/11). |
| **Run integrity** | EXP-022 processed and checkpointed all 400 companies, but **was not finalised**: the final CSVs were never written and the manifest still reads `running`. The result tables were reconstructed read-only from the checkpoint (D-029; `scripts/reconstruct_exp022.py`). The TL has not yet reviewed the reconstruction's `reconciliation.csv`. |
| **Limitations** | Association evidence is **not** proof of ownership (D-017). Name-guessing is the main bottleneck: 307 of 400 companies had no resolving domain or no associated site. A missing VAT number is **not** evidence that a company is unregistered. The yield is a *discovery* yield, not a coverage of correct VAT numbers. |
| **Licence and terms** | robots.txt was followed. **Site terms of use were not reviewed**, and copyright and database rights were not assessed [TO CONFIRM; qualified review] (docs/08 §1.2–§1.3). The UK disclosure rules differ: SI 2015/17 reg. 25 requires no VAT number; SI 2002/2013 reg. 6(1)(g) applies only to information-society-service providers with a VAT-able activity (docs/08 §1.4). |
| **Privacy and publication** | Snippets are redacted for emails and phone numbers, **not for personal names**. The EXP-022 checkpoint, the reconstruction folder and the run folders are not covered by `.gitignore`; each needs review before publication (`docs/privacy_review_checklist.md` §3.2, §4). |

### 2.3 Sources ruled out for UK discovery (already documented)

| Source | Reason | Evidence |
|---|---|---|
| Automated search engines (Google Custom Search JSON API, Brave Search API, DuckDuckGo HTML) | Google: closed to new customers. Brave: needs a payment card. DuckDuckGo: its terms do not allow automated use. No £0, card-free, terms-compliant route exists. | EXP-007, D-008 |
| Common Crawl, EORI, procurement (OCDS), council spend, commercial databases | **Not tested.** Planned as side experiments E5–E9 | docs/00 §E; docs/12 §3 (R3–R6, R8) |

## 3. HMRC VAT registration: manual verification of the EXP-022 candidates

| Field | Record |
|---|---|
| **Provider** | HMRC, through the GOV.UK "Check a UK VAT number" service |
| **Type** | Manual verification (an authorised service) |
| **Data obtained** | For each number: validity, and the HMRC registered **name, town and postcode**. The full address is deliberately not recorded (D-015). |
| **Role** | Verification and attribution of the **9 distinct candidate numbers** found in EXP-022. The checks are logged as **EXP-023**. |
| **Access method** | **Manual only:** one lookup per number in a browser on 24 November 2026, by V. **Never automated or scraped** (D-003). The HMRC VAT API was ruled out:<br>• v1.0 was switched off on 17 Feb 2025;<br>• v2.0 needs OAuth credentials, and production review takes up to 10 working days (EXP-006);<br>• a live probe returned 404 for v1.0 and 401 for v2.0 (EXP-015). |
| **Project files** | `data/verification/exp022_hmrc_manual_checks.csv`; `data/verification/exp022_hmrc_manual_checks_before_hmrc_update.csv` (backup); `data/verification/exp022_hmrc_checklist.md`. Built by `scripts/build_hmrc_register.py`. **The TL has not inspected these files.** |
| **Results** | **9 of 9 VALID.** Attribution under D-027, comparing name and postcode with Companies House: **2 MATCH · 4 AMBIGUOUS · 3 MISMATCH**. These are observed proportions in the verified set only, not a population false-positive rate, precision or recall. |
| **Limitations** | **Validity is not attribution.** 7 of the 9 valid numbers do not strictly match their target company. With n = 9, nothing is statistically reliable. A check is a point-in-time result. Possible explanations for the non-matches (another business, a trading address, a VAT group) were not investigated case by case. |
| **Terms** | The GOV.UK service terms and the HMRC API terms are **not cited** [TO CONFIRM] (docs/08 §3, §8). Results are recorded for evaluation only, not as a dataset for resale. |
| **Privacy and publication** | The AMBIGUOUS and MISMATCH rows may be registrations of other businesses, possibly sole traders, so their names may be personal data. **The original verification files stay private.** Before any publication, review the snippets, URLs and checker information, and redact or aggregate in a separate publication copy (`docs/privacy_review_checklist.md` §2a, §3.3). |

## 4. Germany EXP-024: company websites and VIES manual checks

**Germany status: PARTIAL.** Not fully assessed and not production-ready (`docs/09_international_DE_NO.md`).

### 4.1 German company websites

| Field | Record |
|---|---|
| **Provider** | The websites of 10 large German listed companies: adidas AG, BASF SE, Commerzbank AG, E.ON SE, Fraport AG, Henkel AG & Co. KGaA, Infineon Technologies AG, Mercedes-Benz Group AG, SAP SE and Vonovia SE |
| **Type** | Company-published website evidence (Impressum and legal pages) |
| **Legal context** | §5(1) no. 6 DDG requires in-scope providers to disclose their USt-IdNr. or W-IdNr. **when they hold one**, which makes this route useful but incomplete (docs/09 G5). Not legal advice. |
| **Sample** | A **cross-sector convenience sample**, selected before any identifier was looked up. **Exploratory; not representative** of German companies. |
| **Access method** | Colab, by V. The UK pipeline was not modified; the existing robots-aware `Fetcher` and same-host `legal_links()` were reused. Homepage plus up to 5 legal links; sequential, low-volume requests; 1 s per-host delay. |
| **Results** | 26 page attempts, 22 retrieved. Homepages: 6 HTTP 200 · 3 HTTP 403 (adidas, E.ON, Mercedes-Benz) · 1 not fetched because robots rules disallow it (SAP). **2 USt-IdNr. candidates (BASF SE, Fraport AG)**, each with an explicit label on an official legal page; 0 W-IdNr.; 2/10, descriptive only. |
| **Project files** | Raw pages in `data/raw/germany/EXP-024/` (excluded from Git). Derived evidence in `data/derived/germany/EXP-024/`: `exp024_consolidated_evidence.csv` (`771ab441…ba00`), `exp024_company_summary.csv` (`a63efe07…205e`), `exp024_metadata_reconciliation.csv` (`806bc3de…8fc4`). **The TL has not inspected these files.** |
| **Reproducibility** | ~~The original extraction code **was not preserved**.~~ *(Revised 2026-11-26)* Candidate-extraction logic from the original EXP-024 work has been **recovered** in the working Colab notebook `02_discovery_pipeline_013_rev5.ipynb` (not the complete original pipeline); the exact historical notebook revision present when EXP-024 ran is **not verified**. A ~~independent~~ **separately implemented** reproduction, which reuses the same regex and classification rules (implementation-independent, not methodologically independent) (`src/vatdisc/germany_reproduction.py`; instructions in `docs/germany_exp024_reproduction.md`) matched the original identifier set exactly across 25 preserved HTML files. The two-page regression test (`tests_germany/`) passed on the real pages on 24 Nov 2026. This is **not** ~~a recovery of~~ the original code. |
| **Limitations** | 10 large companies only; zero detected identifiers is **not** evidence that a company has none; the 403 and robots outcomes mean no legal pages were reached for those 4 companies. W-IdNr. extraction is **not** empirically validated: no genuine example was found (docs/09 §5). The HRB register numbers were not checked against the Handelsregister. |
| **Licence and terms** | Full pages are retained privately. Copyright and database rights may apply; site terms were not reviewed [TO CONFIRM] (docs/08 §1.2). |
| **Privacy and publication** | Impressum pages may name board members or contact persons. A preliminary screening found **one email-pattern match** in a context field of the consolidated evidence. Keep the original; redact and review in any publication copy (`docs/privacy_review_checklist.md` §2a, §3.5). |

### 4.2 EU VIES (manual)

| Field | Record |
|---|---|
| **Provider** | European Commission, VIES (VAT Information Exchange System), through its official web interface (docs/09 S3) |
| **Type** | Manual verification |
| **Data obtained** | For each of the 2 EXP-024 candidates: **VALID**, Member State DE, name `---`, address `---`, and a consultation number. |
| **Access method** | Manual checks by V on 24 November 2026, one per number. |
| **Project files** | `data/verification/germany/EXP-024/exp024_vies_manual_checks.csv` (`41a16cf7…58d7`): 2 records, 2 VALID, 0 identity confirmations. |
| **Limitations** | **VIES confirmed validity, not who holds the numbers.** The link to BASF SE and Fraport AG rests on website evidence only. No UK-style name and postcode comparison was possible. Whether VIES ever returns name or address for German numbers is still open (docs/09 Q1). The BZSt routes are not available to this project (§18e UStG; docs/09 §1). |
| **Terms** | VIES service terms are **not cited** [TO CONFIRM] (docs/08 §8). |
| **Privacy and publication** | Company VAT IDs and results only; expected to be low risk. Any checker field is to be confirmed (`docs/privacy_review_checklist.md` §3.5, §3.7). |

## 5. Norway EXP-025: Brønnøysund Register Centre API prototype

**Norway status: PRELIMINARY.** A small technical prototype; not fully assessed and not production-ready (`docs/09_international_DE_NO.md` §9).

| Field | Record |
|---|---|
| **Provider** | Brønnøysundregistrene (Brønnøysund Register Centre), public Enhetsregisteret API (docs/09 S11) |
| **Type** | Official registry data |
| **Data obtained** | Entity records filtered on the public VAT-registration indicator `registrertIMvaregisteret`, plus sub-entities (`underenheter`) and their parent entities. |
| **Why it matters** | In Norway, a VAT-registered entity's VAT number **is** its nine-digit organisation number (docs/09 N1). That allows register-first discovery without crawling (an assessment, not tested at scale). |
| **Access method** | A public API pull by V. The retrieval details are in `data/results/norway/EXP-025/manifest.json` (not transcribed here). The API-pull code is **not in the repository the TL has inspected**; whether it is preserved elsewhere is unknown. |
| **Results** | Main-entity query: **409,095** API-reported results, **50** extracted. Sub-entity query: 5 of 5 extracted; 5 parent lookups succeeded. **60 records, 60 unique, all nine digits and modulus-11 valid**; no missing core fields. In 3 of the 5 VAT-registered sub-entities, the parent's VAT indicator is false. |
| **Project files** | Raw responses in `data/raw/norway/EXP-025/` (excluded from Git). `data/derived/norway/EXP-025/norway_entities.csv` (`9fed8e1f…7251`) and `norway_entities_audited.csv` (`f99a95ba…62df`). `data/results/norway/EXP-025/manifest.json` and `data_quality_audit.json`. **The TL has not inspected these files.** |
| **Limitations** | The 50 main entities are a small extract, not a random sample. 409,095 is the API's own filtered count, not audited coverage. A valid modulus-11 checksum does not prove VAT registration; registration status is as the register reports it. The full VAT Register (history, joint registrations, dates) is **restricted** (Data.altinn.no; docs/09 N5). Sub-entity attribution is unresolved (docs/09 Q4). |
| **Licence and terms** | The 2026-11-20 desk note says the open data is under NLOD with no registration needed. **The NLOD licence and the API terms have not been re-checked** [TO CONFIRM] (docs/08 §5, §8). |
| **Privacy and publication** | A preliminary screening found 60 records in each CSV and no email, URL or absolute-path matches. Organisation identifiers and parent links still need publication review. **Whether any record is a sole proprietorship, and so personal data, is still to be checked** (`docs/privacy_review_checklist.md` §2a, §3.6). |

## 6. Open items for this inventory
- **Licences and terms [TO CONFIRM]:**
  - the OGL text and attribution;
  - the Wikidata licence page;
  - website terms of use (UK and DE);
  - GOV.UK checker and HMRC API terms;
  - VIES terms;
  - NLOD and the Brønnøysund API terms.
- **Untested UK sources:** Common Crawl, EORI, procurement records, council spend, commercial databases (docs/12 §3).
- **Access details not recorded:** the Companies House download URL and date; the Norway API-pull code.
- **Reviews not yet done:**
  - the TL review of the EXP-022 reconstruction's `reconciliation.csv`;
  - the D-010 privacy review (`docs/privacy_review_checklist.md`), which is **not complete**.
