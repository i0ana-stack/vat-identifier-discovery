# Pre-publication privacy and licensing review (D-010)

Complete this **before** any commit is pushed to a public repository. Record who reviewed it and when at the bottom.

> **Publication copy, 26 November 2026.**
> - **Scoped author publication approval recorded on 29 November 2026. Full D-010 review remains open.** Historical status on 26 November: no item ticked or decision final. See sections 7 and 8 below.
> - Sanitised for publication: the reviewer's personal name is replaced with "the project author". Nothing else in the review record is changed. See `PUBLICATION_MANIFEST.md`.
> - Packaging choices made on 2026-11-26 (which files are kept out of the publication package) are listed in `PUBLICATION_MANIFEST.md`. They are **not** a D-010 sign-off and do not tick any item here.

**Status (2026-11-26, publication copy): D-010 is OPEN. The review is not complete and not signed.** ~~Status (2026-11-25): review not started.~~
- This revised checklist was approved for use by the project author on 2026-11-25, with three safeguards (§2).
- **No item has been checked or decided, and D-010 is not complete.**
- *(2026-11-25)* A **preliminary structural and pattern screening** of `data/sample/uk_sample_v1.csv` is recorded in §3.1. It is **not** final privacy clearance and does not tick any item.
- *(2026-11-25)* **Preliminary screening findings for four file groups** (the UK sample, the HMRC verification register, the Germany EXP-024 consolidated evidence, and the Norway EXP-025 entity CSVs) are summarised in §2a. They are **not** final privacy clearance and tick no item.

**Revision note (2026-11-25).** This revision adds the files and risks that arose after the original checklist: the EXP-022 run, the EXP-024 Germany experiment and the EXP-025 Norway prototype. It also corrects two original statements:
- *"Full scraped HTML pages. We store only URLs, page hashes and short redacted snippets."* This was true of the UK pipeline but **is no longer true of the project as a whole**. It is replaced in §1.
- *"`data/manual_audit/e13_exploratory_review_2026-11-23.csv`: business website URLs only, no personal names, no social media URLs."* This **omitted the reviewer's name**. It is corrected in §3.4.

Every other original item and decision is kept. Paths of files that exist only on the project author's private Drive are as documented in `docs/04_experiment_log.md`; **the TL has not inspected those files.**

**Labels**
- **[CONFIRMED]:** established fact. The source is given (TL check with date, code, or "reported by the project author").
- **[TO INSPECT]:** not yet checked. It may or may not be a problem.
- **[POSSIBLE RISK]:** a general expectation, not a finding about these files.

**Three separate decisions for each file or group.** They are independent of one another:
- **Git:** is it committed, or excluded (by `.gitignore` or by not adding it)?
- **Publication:** if committed, is it safe as it is, or is a separate publication copy needed (§2)?
- **Retention:** where is the original kept privately, who can access it, and for how long?

---

## 1. Never in the repository
- [ ] Companies House bulk ZIPs or CSVs (`data/raw/`), and Parquet files of the full population (`*.parquet`). Both are enforced by `.gitignore`.
- [ ] Credentials, tokens or `.env` files.
- [ ] **Raw retained web and API content (replaces the original HTML statement):**
  - **UK pipeline:** stores no raw HTML. Only URLs, page hashes and short context snippets, redacted for emails and phone numbers only. [CONFIRMED: code, D-010, D-016]
  - **EXP-024 (Germany):** stores **full HTML pages** under `data/raw/germany/EXP-024/`: 25 HTML files (22 HTTP 200 pages and 3 HTTP 403 response bodies), plus `page_metadata.json` per company and the `adidas_pilot/` folder. [CONFIRMED: reported by the project author]
  - **EXP-025 (Norway):** stores **raw API responses** under `data/raw/norway/EXP-025/`. [CONFIRMED: reported by the project author]
  - Both sit under `data/raw/`, which `.gitignore` excludes. [CONFIRMED: TL check of the workspace `.gitignore`, 2026-11-25; the Drive copy of `.gitignore` is not hash-verified]
  - [ ] Confirm that no raw page or response appears anywhere in the commit, including copies outside `data/raw/`.
- [ ] Names of individuals, personal emails, personal phone numbers, home addresses.

## 2. Principle: originals are preserved; publication copies are separate (added 2026-11-25)
- [ ] **Never redact, trim or overwrite an evidence file in place.** Originals stay unchanged, with their recorded hashes, because experiment results and reproduction tests depend on them.
- [ ] **Where a file needs redaction or column removal before publication,** create a **separate publication copy**:
  - in a separate location (proposed convention: `data/public/`, mirroring the original path);
  - named so it cannot be mistaken for the original (proposed convention: suffix `_public`);
  - with a short provenance note recording the original path, the original SHA256, what was removed or redacted and why, the date, and **the publication copy's own SHA256**.
- [ ] **A publication copy does not by itself authorise publication.** Each copy needs its own review against this checklist, recorded here, before it is committed.
- [ ] **Only reviewed publication copies are committed.** Their originals stay excluded from Git and retained privately.
- [ ] **Historical records are not altered.** Original evidence hashes, historical experiment references (docs/04 and other docs) and reproduction records (manifests, recorded hashes, test results) stay as recorded. A publication copy never replaces an original in any of them, and no historical result is changed. Docs that cite an original keep citing it; the publication copy is referenced as derived from it.

## 2a. Preliminary screening findings, 25 November 2026 (NOT final privacy clearance)
These are **preliminary screening findings**, reported by the project author from Colab, except where a TL check is stated.
- They tick no checkbox, approve no publication and do not complete D-010.
- **No source file was modified, and no publication copy was created.**
- Details sit in each file's section.

| File group | Preliminary finding | Section |
|---|---|---|
| UK sample (`uk_sample_v1.csv`) | 400 records; no email matches; 14 phone-pattern matches inspected, all false positives. Full addresses should not appear in publication copies. **The postcode decision remains open.** | §3.1, §6 item 1 |
| HMRC verification register | 9 VALID; only **2 strict identity matches**, 4 AMBIGUOUS, 3 MISMATCH (EXP-023). Keep the originals private. Review evidence snippets, URLs and checker information before any publication. | §3.3 |
| Germany EXP-024 consolidated evidence | **One email-pattern match**, in the context field of row index 1 of `exp024_consolidated_evidence.csv`. Preserve the original; redact and review the context in any publication copy. | §3.5 |
| Norway EXP-025 entity CSVs | 60 records in each CSV; no email, URL or absolute-path pattern matches. Organisation identifiers and parent links still need publication review. | §3.6 |

## 3. File by file

### 3.1 Companies House sample
- **`data/sample/uk_sample_v1.csv`**
  - [CONFIRMED: TL check of the header, 2026-11-25] It contains `addr_line1` and `addr_line2`. Original note kept: registered offices of micro companies are sometimes a director's home. *Original recommendation: publish company number, name, town, postcode and strata fields only.*
  - [TO INSPECT] Whether any row's address is visibly a home address. Not needed if both address columns are removed from the publication copy.
  - Note: Notebooks 01 and 02 expect the original file at this path. NB01 regenerates it from the public Companies House snapshot, so a public repository can omit the original and still be reproducible.
  - **Preliminary review, 2026-11-25: structural and pattern screening. NOT final privacy clearance.**
    - **Scope:** the original file, SHA256 `0e7e9f65cd585ad8b99b82d5f49125ab24e9fbd18c26da3cd08b3a28cb61a2df`. **The original was not modified.** No publication copy has been created.
    - **Performed by:** the project author, in Colab; results as reported.
    - **TL corroboration (2026-11-25):** on the TL's workspace copy, which has the same SHA256, the TL re-ran the structural counts below and got the same result: the row and column counts, the uniqueness checks, the company-number format check, the maximum company-name length and the column fill counts. **The TL did not re-run the email, phone and URL pattern screening;** those results are as reported.
    - **Results:**
      - 400 records and 33 columns.
      - `sample_id`, `company_number` and `sample_key` are each unique: 400 distinct values, 0 duplicates.
      - All 400 company numbers match the expected UK Companies House format.
      - **Email:** no matches.
      - **Phone:** no confirmed phone numbers. The 14 regex matches were all in `sample_key`; each was inspected and is a hexadecimal-looking identifier, i.e. a false positive.
      - No URL, email or phone matches in `company_name` or the populated previous-name fields.
      - Maximum `company_name` length: 53 characters. No name field exceeds 100 characters.
      - `previous_name_1` to `previous_name_3`: 64 populated entries in total. `previous_name_4` to `previous_name_10`: entirely empty.
      - Fill counts: `addr_line1` 400 rows; `addr_line2` 243; full `postcode` 400; `post_town` 399; `county` 120.
    - **What this screening does not establish:**
      - That no address is a home address.
      - That no company name or previous name identifies an individual. Names were screened for patterns only, not reviewed in context.
      - Anything about the other files in this checklist.
    - **Preliminary publication recommendation (2026-11-25; not yet a recorded decision, §6 item 1):**
      - **Exclude `addr_line1`, `addr_line2` and the full `postcode`** from any separate publication copy (§2).
      - **Retain the original unchanged**, under the hash above.
      - **Company names, previous names, towns and counties are provisionally retainable,** pending a contextual disclosure review.
      - This differs from the original recommendation above, which kept the postcode.
      - *(Added 2026-11-25)* Postcode alternatives under consideration are listed in §6, decision 1. **No option has been selected.**
  - [ ] **Git:** commit the original, or only a publication copy without the address columns.
  - [ ] **Publication:** if a copy, it holds company number, name, town, postcode and strata fields only (the original recommendation). *(See the 2026-11-25 preliminary recommendation above, which also excludes the full postcode.)*
  - [ ] **Retention:** where the original with addresses is kept.

### 3.2 UK pipeline outputs
- **`data/results/*/vat_candidates.csv`** (original item)
  - [CONFIRMED: code, D-016] Snippets are auto-redacted for emails and phone numbers. **Personal names are not redacted** (docs/08 §2.2).
  - [TO INSPECT] Spot-check 100% of rows for any remaining personal data.
  - [ ] **Git** · [ ] **Publication:** as-is, or a redacted copy · [ ] **Retention**
- **`data/results/*/hmrc_manual_checks_*.csv`** (original item)
  - [CONFIRMED: design, D-015] Name, town and postcode only.
  - [TO INSPECT] Confirm that no full addresses slipped in.
  - [ ] **Git** · [ ] **Publication** · [ ] **Retention**
- **EXP-022 run folder `run_20261123T215449Z/`** (added 2026-11-25; path as on Drive)
  - [CONFIRMED: code; docs/08 §2.1] `checkpoint_companies.jsonl` holds each company's domain attempts and VAT candidates, **including the same context snippets** that a `vat_candidates.csv` would hold. This run never wrote that CSV; the reconstruction was derived from the checkpoint.
  - [CONFIRMED: reported by the project author] The folder also holds `run_manifest.json` and `wikidata_websites.csv`.
  - [TO INSPECT] Every candidate record in the checkpoint, for personal names and any other personal data. Whether the manifest and the Wikidata CSV hold anything personal (expected: no).
  - [ ] **Git:** the checkpoint is committed only as a reviewed publication copy, or not at all.
  - [ ] **Publication** · [ ] **Retention:** the original checkpoint is the source of the D-029 reconstruction; keep it unchanged.
- **Failed attempt `run_20261123T213533Z/`** (added 2026-11-25; excluded from results)
  - [CONFIRMED: reported by the project author] It contains a checkpoint, a manifest and a Wikidata CSV.
  - [TO INSPECT] Its contents, if it is to be published.
  - [ ] **Git** · [ ] **Publication** · [ ] **Retention**
- **Pilot run folders** (`data/results/pilot/run1_20261123_failed/`, run 2, `run_20261123T174111Z`, `run_20261123T183608Z`) (added 2026-11-25)
  - [CONFIRMED: docs/04] Run 4 found 0 VAT candidates; runs 2 and 3 also reported 0.
  - [TO INSPECT] What the domain-attempt files contain in each folder.
  - [ ] **Git** · [ ] **Publication** · [ ] **Retention**
- **`data/derived/exp022_reconstruction/`** (original item, added 2026-11-24)
  - [CONFIRMED: script design, D-029] It contains VAT candidates and redacted context snippets.
  - [CONFIRMED: TL check, 2026-11-25] It is not covered by `.gitignore`.
  - [TO INSPECT] Spot-check every candidate row.
  - [ ] **Git:** commit a reviewed copy, or exclude the folder · [ ] **Publication** · [ ] **Retention**

### 3.3 UK verification
- **`data/verification/exp022_hmrc_manual_checks.csv` and `..._before_hmrc_update.csv`** (original item, added 2026-11-24)
  - [CONFIRMED: design, D-015] HMRC registered name, town and postcode only.
  - [TO INSPECT] Confirm that no full address was recorded.
  - [POSSIBLE RISK] (original wording kept) MISMATCH and AMBIGUOUS rows may be registrations of other businesses, possibly sole traders, so treat their HMRC names as potential personal data.
  - Under §2: **the originals stay unchanged.** Redaction or aggregation goes into a publication copy.
  - [TO INSPECT] Whether a `checker` column holds a person's name (see §3.7).
  - **Preliminary screening, 2026-11-25 (NOT final clearance; as reported by the project author):**
    - **Content:** 9 VALID HMRC results, but only **2 strict identity matches**; 4 AMBIGUOUS and 3 MISMATCH (consistent with EXP-023).
    - **Recommendation:** keep the original verification files **private**. Before any publication, review the evidence snippets, URLs and checker information they contain.
    - No pattern-screening counts were reported for these files. The [TO INSPECT] items above remain open.
  - [ ] **Git:** only a publication copy · [ ] **Publication:** redact or aggregate the non-MATCH names · [ ] **Retention**
- **HMRC register builder outputs** (added 2026-11-25): the checklist, the provenance file and any `_scored.csv` that `scripts/build_hmrc_register.py` writes to `data/verification/`.
  - [TO INSPECT] They have the same potential personal-data content as the register.
  - [ ] **Git** · [ ] **Publication** · [ ] **Retention**

### 3.4 Manual audit records
- **`data/results/e13_manual_audit_sheet.csv`** (original item)
  - Original requirements kept: no personal names; social profiles recorded as `SOCIAL_PROFILE` only.
  - [CONFIRMED: TL check] The TL's copy is **0 bytes**, emptied by a TL error on 2026-11-20. Both repository packages the TL still holds from 2026-11-23 contain the same empty file.
  - [TO INSPECT] **The Drive copy's state remains unresolved until it is checked directly on Drive.**
  - Original decision kept: publish, regenerate or drop it (EXP-021).
  - [ ] **Git** · [ ] **Publication** · [ ] **Retention**
- **`data/manual_audit/e13_exploratory_review_2026-11-23.csv`** (corrected 2026-11-25)
  - [CONFIRMED: TL viewed the full file, 2026-11-24; SHA256 `01266fa32a390e6e2066da33e32cb65fd341b7c3198a3aa00028411c6dd620b2`] It holds:
    - 3 company rows and 2 business website URLs;
    - no social media URLs (the third company is recorded as `SOCIAL_PROFILE`, with its URLs not recorded);
    - no third-party personal names, emails or phone numbers;
    - **the reviewer's personal name in the `reviewed_by` column of all 3 rows.**
  - **The original stays unchanged** under this hash; it is the record of EXP-021.
  - Any version with the reviewer's name removed or replaced must be a **separate publication copy** (§2), with provenance and its own SHA256.
  - Decision on the reviewer's name: §3.7.
  - [ ] **Git** · [ ] **Publication** · [ ] **Retention**

### 3.5 Germany, EXP-024 (added 2026-11-25)
- **Raw pages `data/raw/germany/EXP-024/`**
  - [CONFIRMED] What it holds and where: §1.
  - [POSSIBLE RISK] Impressum and legal pages commonly name board members, managing directors or contact persons. Treat the pages as possibly containing personal data.
  - [TO INSPECT] Not needed for publication, since the pages are never committed.
  - The pages are needed for `tests_germany` (which skips without them) and for any rerun of the reproduction.
  - [ ] **Git:** never committed (`data/raw/`) · [ ] **Retention:** location, access and retention period for the originals
- **Derived evidence `data/derived/germany/EXP-024/`**: the evidence JSON files, `exp024_consolidated_evidence.csv` (`771ab441…ba00`), `exp024_company_summary.csv` (`a63efe07…205e`) and `exp024_metadata_reconciliation.csv` (`806bc3de…8fc4`).
  - [CONFIRMED: TL check, 2026-11-25] Not covered by `.gitignore`.
  - [CONFIRMED: docs/04] The Germany path has **no automatic redaction**.
  - [TO INSPECT] Every context field, for personal names, emails or phone numbers.
  - **Preliminary screening, 2026-11-25 (NOT final clearance; as reported by the project author):**
    - [CONFIRMED: reported] **One email-pattern match** in `exp024_consolidated_evidence.csv`, **row index 1, in the context field**.
      - This confirms that the Germany path's context fields can carry contact data.
    - [TO INSPECT]:
      - whether the address is a personal or a generic company address;
      - the rest of that context field;
      - the other files in this folder (the evidence JSON files, `exp024_company_summary.csv`, `exp024_metadata_reconciliation.csv`), for which no screening results were reported.
    - **Preserve the original unchanged** (sha256 `771ab441…ba00`). **Redact and review the context in any publication copy** (§2).
  - [ ] **Git** · [ ] **Publication:** as-is, or a redacted copy · [ ] **Retention**
- **Reproduction outputs `data/derived/germany/EXP-024/reproducibility/`**: `exp024_independent_reproduction.csv` (`d272de8f…f1ad`) and `exp024_reproduction_manifest.json` (`2de26080…e6ae`).
  - [CONFIRMED: from the code's columns] The CSV holds company folder, page, identifier and identifier type only. A synthetic two-row CSV of that form reproduces the recorded hash (docs/04).
  - [TO INSPECT] The manifest's `input_html_sha256` keys are file paths. Confirm that nothing else personal is present.
  - [ ] **Git** · [ ] **Publication** · [ ] **Retention**
- **VIES record `data/verification/germany/EXP-024/exp024_vies_manual_checks.csv`** (`41a16cf7…58d7`)
  - [CONFIRMED: reported by the project author] It holds 2 company VAT IDs, VALID results and consultation numbers; name and address came back as `---`.
  - [TO INSPECT] Any checker or reviewer field (§3.7).
  - [ ] **Git** · [ ] **Publication** · [ ] **Retention**

### 3.6 Norway, EXP-025 (added 2026-11-25)
- **Raw API responses `data/raw/norway/EXP-025/`**
  - [CONFIRMED] Retained and excluded from Git: §1.
  - [ ] **Retention:** location, access and retention period
- **`data/derived/norway/EXP-025/norway_entities.csv` (`9fed8e1f…7251`) and `norway_entities_audited.csv` (`f99a95ba…62df`)**
  - [CONFIRMED: TL check, 2026-11-25] Not covered by `.gitignore`.
  - [POSSIBLE RISK] If any of the 60 records is a sole proprietorship or another person-named entity, its name and address are personal data (docs/09 §9.5 Q1).
  - [TO INSPECT] The entity type of all 60 records.
  - **Preliminary screening, 2026-11-25 (NOT final clearance; as reported by the project author):**
    - **60 records in each CSV.**
    - **No** email, URL or absolute-path pattern matches.
    - Organisation identifiers and parent links **still require publication review**.
    - The entity-type check above (possible sole proprietorships) **remains open**. The pattern screening does not answer it.
  - [ ] **Git** · [ ] **Publication:** as-is, or a copy without person-named entities · [ ] **Retention**
- **`data/results/norway/EXP-025/manifest.json` and `data_quality_audit.json`**
  - [TO INSPECT] Expected to hold aggregate counts only.
  - [ ] **Git** · [ ] **Publication** · [ ] **Retention**

### 3.7 Reviewer and checker names (added 2026-11-25)
- [CONFIRMED] The `reviewed_by` column of the exploratory review CSV contains the reviewer's personal name (§3.4).
- [TO INSPECT] Checker or reviewer fields in the HMRC register (§3.3) and the VIES record (§3.5).
- [ ] **Publication:** keep the name (the author's choice to be credited), or use a role or initials, **consistently across all manual records**. Any change goes into publication copies only (§2), each with provenance and its own SHA256; originals are not edited.

### 3.8 Notebooks (original item extended 2026-11-25)
- Original requirement kept: clear any output cells that print personal data, and re-run with outputs if needed.
- **Repository notebooks** `notebooks/01_companies_house_ingest_and_sample.ipynb` and `notebooks/02_discovery_pipeline.ipynb`.
  - [TO INSPECT] Their saved outputs.
- **Colab working copies** `02_discovery_pipeline_013_rev5.ipynb` ~~and `02_discovery_pipeline_013_rev5 (2).ipynb` (the second has the Germany cells, at least to cell 125)~~. *(Revised 2026-11-26: the Drive working notebook `02_discovery_pipeline_013_rev5.ipynb` contains the Germany EXP-024 cells, including cell 125; it was inspected read-only. A copy named `02_discovery_pipeline_013_rev5 (2).ipynb` appears in earlier records, but no file with that name was found on Drive and it has not been inspected, so its existence and contents are unverified.)*
  - [CONFIRMED: reported by the project author] They differ from the repository notebook.
  - [TO INSPECT] All output cells, which may print candidates, snippets, HMRC results or page text. Also notebook metadata, such as Colab provenance or Drive paths.
  - [ ] **Git:** decide whether the working copies are published at all, or only the repository notebooks.
  - [ ] **Publication:** outputs cleared, or a reviewed copy.
  - [ ] **Retention:** keep the working copies privately as the record of cells 123–125.

### 3.9 Figures and docs (original item)
- [ ] Aggregate numbers only, unless an example is needed. Examples use companies, not people.
- [TO INSPECT] Docs cite company names, company numbers, two German VAT IDs (BASF SE, Fraport AG) and two business URLs from EXP-021. These are expected to be company data, not personal data. Confirm that no person is named apart from the project author.

## 4. `.gitignore` gaps (added 2026-11-25)
- [CONFIRMED: TL check of the workspace copy, 2026-11-25] `.gitignore` excludes only `data/raw/`, `data/interim/`, `*.parquet`, `*.zip`, `.env`, `*.key`, `__pycache__/`, `.ipynb_checkpoints/` and `.pytest_cache/`.
- [CONFIRMED] **Not excluded:**
  - the UK run folders;
  - `data/derived/` (the EXP-022 reconstruction, Germany and Norway outputs);
  - `data/verification/` (the HMRC register and the VIES record);
  - Colab working copies, if placed inside the repository.
- [ ] **Git decision:** add every original that will not be published to `.gitignore`, so that only reviewed publication copies (§2) and reviewed files can be committed.
- [ ] Confirm that the Drive copy of `.gitignore` matches the reviewed version before the first push.
- [ ] Before pushing, check the list of staged files against this checklist.

## 5. Licences and terms
- [ ] Companies House data: Open Government Licence v3.0. Attribution is in the README. [CONFIRMED: README, "Data licences" section]
- [ ] Wikidata: CC0. [CONFIRMED: README]
- [ ] Websites visited: the publication does not reproduce their content beyond short identifying snippets.
- [ ] HMRC checker results: recorded for evaluation only. **Not presented as a dataset for resale.**
- [ ] *(Added 2026-11-25)* **German websites (EXP-024):** full pages are retained privately. Copyright and database rights may apply (docs/08 §1.2). Never republish page content; publish identifiers, URLs and short context at most.
- [ ] *(Added 2026-11-25)* **Brønnøysundregistrene open data (EXP-025):** the NLOD licence and the API terms have not been re-checked (docs/08 §5, §8). Confirm the attribution and reuse conditions before publishing the entity CSVs.
- [ ] *(Added 2026-11-25)* **VIES and GOV.UK checker results:** their service terms are not cited (docs/08 §8). Results are recorded for evaluation only, as with HMRC above.
- *(Added 2026-11-25)* **Not legal advice.** No qualified legal or data-protection review has been carried out (docs/08). This checklist records decisions, not compliance.

## 6. Decisions to record (added 2026-11-25)
Write each decision here with its date. Each covers Git, publication and retention separately.
1. Sample address columns: original kept privately; publication copy without them, or not published. *(Preliminary recommendation recorded in §3.1 on 2026-11-25: exclude `addr_line1`, `addr_line2` and the full `postcode`. **Not yet decided.**)*
   - *Postcode: alternatives under consideration (added 2026-11-25; **no option selected or approved**):*
     - **Option A:** exclude the full postcode entirely from any publication copy.
     - **Option B:** derive and retain **only the outward postcode code** in a separate publication copy (§2), subject to a re-identification review.
     - **Option C:** retain the full postcode **only in the private original**.
     - Under §2 the original file stays unchanged, with its full postcode, whichever option is chosen.
2. HMRC register and builder outputs: originals kept privately; non-MATCH names redacted or aggregated in a publication copy, or not published.
3. EXP-022 checkpoint and reconstruction: published after review (as a copy), or excluded.
4. Germany raw pages: retention location and period. Germany derived evidence: published after review (as a copy), or excluded.
5. Norway raw responses: retention. Entity CSVs: published after the entity-type check (as a copy), or excluded.
6. Notebook working copies: published with outputs cleared, or kept private.
7. Reviewer and checker names: kept, or a role or initials in the publication copies.
   - **Decision (2026-11-27):** The project author explicitly approved retaining her first name in the publication package. Existing authorship references may remain. Private verification and manual review records remain excluded. This decision does not authorise disclosure of third-party personal information.
8. `.gitignore` additions.
9. The original E13 sheet: publish, regenerate or drop, once its Drive state has been checked directly.

Reviewed by: ________ Date: ________

## 7. Publication-package decision record — 27 November 2026

The project author approved the following exclusions and retention policy in chat on 27 November. This addendum applies only to the separate 46-file submission package, not the private research repository. Historical checklist entries above are preserved as historical records.

1. Exclude the entire original UK sample, including addresses and postcodes.
2. Exclude HMRC registers and builder outputs; report aggregate findings only.
3. Exclude EXP-022 checkpoints and reconstruction data; retain reconstruction code.
4. Exclude German raw pages, derived evidence and VIES records.
5. Exclude Norwegian raw responses and entity-level records.
6. Exclude working notebooks; include only corrected, output-free repository notebooks.
7. Retain the author's first name; keep private review records excluded and existing role-label sanitisation.
8. Retain the publication .gitignore exclusions; verify staged files before push.
9. Exclude the original E13 sheet without regeneration; its Drive state is not established.

Retention policy: preserve original evidence in restricted private Drive storage through recruitment, then reassess necessity. Actual access permissions and eventual deletion are not verified. Separate publication directory and manifest provenance are used instead of the proposed _public naming convention.

Evidence: 46 intended files; 18 generated caches excluded from the review archive; both notebooks have zero saved outputs and minimal metadata. Author-reported screening found no credential matches; two illustrative German identifiers, seven generic Colab paths and five synthetic contact matches were reviewed. This is targeted screening, not exhaustive contextual or legal clearance. Source terms remain unresolved.

**Decision approval:** project author, 27 November 2026. **D-010 formal sign-off remains open**; no public push is authorised by this record alone.


## 8. Scoped author publication sign-off — 29 November 2026

The project author explicitly confirmed in chat that only the reviewed delivery package will be uploaded, private evidence will remain in restricted storage, and sharing the reviewed publication files is approved subject to documented privacy and licensing limitations. This supersedes the earlier lack of author approval, not the outstanding technical or legal review items. No claim of exhaustive contextual review, verified Drive permissions, or legal clearance is made. Full D-010 remains open. Historical checkboxes and review records above are retained.
