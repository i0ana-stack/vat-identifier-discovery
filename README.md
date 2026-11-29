# VAT Identifier Discovery: UK proof of concept

*Veridion Data Assets Intern technical challenge.* **Project spend: £0.**

> Submission status (29 November 2026): proof of concept completed with the limitations below.
> - **EXP-022 was not finalised.** The full 400-company run (`run_20261123T215449Z`) processed and checkpointed all 400 companies, but the notebook's final-results step never wrote its four result CSVs, and the run manifest still reads `running`.
> - Its interim result tables were **reconstructed read-only from the run's checkpoint** (D-029), not produced by the final-results step.
> - **All 9 distinct candidate VAT numbers were checked manually on GOV.UK (24 Nov 2026) and are HMRC-valid**, but only **2 of 9** strictly match the target company (EXP-023).
> - **Germany:** partial (EXP-024). **Norway:** preliminary (EXP-025). See `docs/09_international_DE_NO.md`.
> - **Author approved scoped publication on 29 November 2026; full D-010 review remains open (exhaustive contextual review, private-storage access and source terms unverified).** (`docs/privacy_review_checklist.md`).
> - No precision, recall, false-negative rate or population false-positive rate is claimed.
> - See `SUBMISSION.md` and `docs/11_results_analysis.md`.

This is my individual technical challenge, completed with AI assistance as disclosed in `SUBMISSION.md`.

## Interim discovery results (EXP-022; discovery stage, before verification)
- **400/400** companies processed and checkpointed, with 0 company-level errors. Processing-loop wall time: 284 s, with 6 workers.
- **How these results were produced:**
  - The notebook's final-results step never completed. Its four result CSVs (company outcomes, domain attempts, VAT candidates, pipeline errors) were never written, and the run manifest still reads `running`.
  - The result tables were **reconstructed read-only** from the run's `checkpoint_companies.jsonl` (D-029; `scripts/reconstruct_exp022.py`), into a separate folder. The run folder was left unchanged.
  - The reconstruction method was validated byte-for-byte on a simulated run only.
  - **The reconstruction's reconciliation against the originally reported figures has not yet been reviewed by the AI assistant (historical label: TL).**
- **9 companies** have at least one checksum-valid VAT candidate, with 9 distinct numbers:
  - 6 on sites with association evidence (5 STRONG, 1 MEDIUM);
  - 3 on sites with no association evidence.
- **Weighted candidate discovery yield** (covered Companies House frame): **≈ 1.684%**, approx. 95% CI **0.31%–3.06%**.
  - It is a *discovery* yield, not coverage of verified, correctly matched VAT numbers.
  - The 779 `OTHER` companies were not sampled and are a stated coverage limitation.

## HMRC verification and entity attribution (EXP-023)
Checked manually on the GOV.UK checker on 24 November 2026. Actual spend: £0.
- **HMRC validity: 9/9 VALID.** Every candidate is a real UK VAT registration.
- **Entity attribution** (normalised registered name and postcode vs Companies House; D-027):
  - **2/9 (22.2%) strict match:** both agree;
  - **4/9 ambiguous:** exactly one agrees. Unresolved, and **not** counted as false positives;
  - **3/9 (33.3%) observed mismatch:** neither agrees.

  These are proportions in this manually verified candidate set, **not a population-wide false-positive rate**.
- **By website evidence (descriptive, very small n):** STRONG (n = 5): 2 match, 3 ambiguous, 0 mismatch. MEDIUM (n = 1): 1 mismatch. NONE (n = 3): 1 ambiguous, 2 mismatch.
- **Lesson:** HMRC validity is not attribution. A valid number on a website can belong to someone else.
- **Not claimed:** precision, recall, false-negative rate or prevalence. There is no ground truth for companies where nothing was found.

## Question
Can a UK company → VAT registration number dataset be built from the open web, and with what coverage and precision?

## Repository map
| Path | What |
|---|---|
| `docs/01_requirements_traceability.md` | Requirement → evidence → status |
| `docs/02_decision_log.md` | Every significant decision, with who made it |
| `docs/03_source_inventory.md` | Source inventory: Companies House, UK websites (with Wikidata and generated domains), HMRC manual verification, Germany EXP-024 and VIES, Norway EXP-025. Unknown licences and terms are marked [TO CONFIRM] |
| `docs/04_experiment_log.md` | What was run, what came back, the number |
| `docs/05_sampling_design.md` | Frame, strata, weights, limitations |
| `docs/06_economics.md` | PoC spend (£0); observed throughput; illustrative extrapolations (not forecasts); production cost categories |
| `docs/07_scaling.md` | Bottlenecks, monitoring, refresh, provenance, recovery, human review |
| `docs/08_legal_governance_risk.md` | DRAFT legal, privacy and governance analysis, risk register and production gates (not legal advice; no qualified review) |
| `docs/09_international_DE_NO.md` | Beyond the UK: Germany (partial; 3 open questions; small website experiment EXP-024, 2/10 candidates, both VIES-valid, holder identity unconfirmed); Norway (preliminary; register-first case; small API prototype EXP-025; not fully assessed) |
| `docs/11_results_analysis.md` | Interim results of the full 400-company run (EXP-022; not finalised) |
| `notebooks/01_companies_house_ingest_and_sample.ipynb` | Ingest, validation, frame and sample. Corrected publication copy: portable setup, archive validation, fresh private output directory; saved outputs cleared |
| `notebooks/02_discovery_pipeline.ipynb` | £0 website discovery and VAT candidate extraction (pilot, then full). Corrected publication derivative of **nb02-rev5** (29 cells), with explicit live-run opt-in and portable setup; saved outputs cleared. Not byte-identical to the historical release. See the provenance note below |
| `src/vatdisc/` | Library code (ingest, sample, estimate, checksum, normalise, discover_web) |
| `scripts/` | Analysis scripts. `scripts/reconstruct_exp022.py`: read-only reconstruction of the EXP-022 interim results from the run checkpoint (D-029) |
| `tests/` | `pytest` suite (141 tests, all offline) |
| `src/vatdisc/germany_reproduction.py` | EXP-024 extraction reproduction (Germany), **separately implemented** on the preserved HTML but reusing the **same regex and classification rules** as the original notebook code: implementation-independent, **not** methodologically independent. **Not** the original EXP-024 code. Candidate-extraction logic from the original EXP-024 work has been recovered in the working Colab notebook (not the complete original pipeline); the exact historical notebook revision is unverified (`docs/09_international_DE_NO.md` §3a). Instructions: `docs/germany_exp024_reproduction.md` |
| `docs/e13_manual_audit_protocol.md` | Manual search audit protocol (exploratory, not a recall estimate). Closed with reduced scope (D-026). |
| `docs/privacy_review_checklist.md` | Scoped author approval recorded; full review remains open |
| `data/sample/` | Sample manifest (seed, fingerprint, input-file hashes) and aggregate frame and representativeness tables (Open Government Licence data). The 400-company sample file itself is kept privately; see *Reproduce* |

**Notebook provenance note.**
- The two publication notebooks were corrected on 27 November 2026 for portability and safety. These changes do not establish which exact notebook bytes were executed historically.
- EXP-020 and EXP-022 are recorded as using vatdisc 0.1.3 with nb02-rev5 (`docs/04_experiment_log.md`).
- For EXP-022, vatdisc 0.1.3 was confirmed from the run manifest. The run used a Colab copy named `02_discovery_pipeline_013_rev5.ipynb`, which **has not been byte-compared** with the repository file.
- The notebook's guards check the library version, the exact test count and the sample fingerprint before any web request. They do **not** establish that the Colab copy is byte-for-byte identical to the repository notebook.
- The Germany EXP-024 cells are in the Drive working notebook `02_discovery_pipeline_013_rev5.ipynb` (inspected read-only on 26 November 2026), which **differs** from the repository file. Earlier records also named a copy `02_discovery_pipeline_013_rev5 (2).ipynb`. No file with that name was found on Drive, and it has not been inspected, so its existence and contents are unverified.

## What this package does not contain
This is a publication copy, built from an explicit list of files. Every file and every change made for publication is listed in `PUBLICATION_MANIFEST.md`. Kept privately and **not included**:
- the original 400-company sample file, which contains registered-office addresses;
- the exploratory manual-audit record (EXP-021), whose publication privacy review is not complete;
- raw evidence (German HTML pages, Norwegian API responses), run folders and checkpoints, derived data, and the HMRC and VIES verification records;
- the Germany regression test (`tests_germany/`), which contains the two German identifiers and needs the private HTML pages;
- internal planning and working documents (`docs/00_audit_and_execution_plan.md`, `docs/10_interview_prep.md`, `docs/12_final_gap_closure_plan.md`, `docs/CHANGELOG.md`) and the original assignment brief.

The supporting documents still cite some of these files by path, for provenance; those paths do not resolve in this package. German VAT identifiers and VIES request IDs are withheld in the supporting documents. **Author approved scoped publication on 29 November 2026; full D-010 review remains open (exhaustive contextual review, private-storage access and source terms unverified).** (`docs/privacy_review_checklist.md`).

## Quick start: offline reviewer checks

From the repository root, in an isolated Python environment, install the dependencies and run:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python -m pytest tests/test_discover_web.py::test_discover_company_end_to_end_offline -v
```

Dependency installation requires package access; the tests themselves are offline. No private sample or live website requests are needed for these tests. The focused test exercises discovery using offline fixtures, not real-world coverage or HMRC verification.

**QA on 27 November 2026:** Python 3.13.18 in Colab; 141 tests passed before and after notebook corrections. The focused offline test passed separately. Targeted notebook checks passed for portable Notebook 01 setup, Notebook 02 missing-sample rejection, five disabled live-run guards, six synthetic archive scenarios and existing sample-directory rejection with unchanged file content. Full historical notebook execution and exact sample regeneration were not repeated. Dependency minimums are specified in `requirements.txt`; this is not a locked environment.

## Reproduce
The 400-company sample file (`data/sample/uk_sample_v1.csv`) is **not included** in this package. Exact regeneration depends on access to the Companies House snapshot of 1 November 2026, retained privately. Older snapshots may not remain available from Companies House. **This package alone does not reproduce the exact sample.**

1. Obtain the Companies House *Basic Company Data* snapshot of **2026-11-01** (7 ZIPs). Check SHA-256 hashes against `data/sample/sample_manifest.json`. A different snapshot gives a different sample.
2. Install dependencies as above. Open `notebooks/01_companies_house_ingest_and_sample.ipynb` in Colab or a suitable notebook environment. Before its setup cell, set `VATDISC_PROJECT_DIR` to the repository root using `os.environ` if automatic discovery is ambiguous. Set `VATDISC_ZIP_DIR` to the private ZIP directory (default: `data/raw`) and `VATDISC_WORK_DIR` to a private writable workspace (default: `data/interim`), if needed.
3. Execute Notebook 01 in order. It creates a fresh `sample_regeneration_*` directory under the workspace, with the sample at `sample/uk_sample_v1.csv` inside that directory. It rejects an existing sample output directory. Check the reported fingerprint against the reference in `data/sample/sample_manifest.json` and `docs/05_sampling_design.md` §5. A matching fingerprint establishes the same sorted company-number set, not byte-identical CSV content.
4. Only if live discovery is explicitly intended, copy the verified sample to `data/sample/uk_sample_v1.csv` in a **private repository copy**, without overwriting historical evidence. Open Notebook 02 with that repository selected. Review scope, access permissions and run configuration before setting `CONFIRM_LIVE_RUN=True` in its configuration cell. The default is disabled; full mode additionally requires `CONFIRM_FULL_RUN=True`. Keep `MAX_WORKERS` at or below six. Do not enable live execution merely to review this project.
5. `scripts/reconstruct_exp022.py` and `scripts/build_hmrc_register.py` require private run and verification files; they can be inspected but not rerun from this package alone.

## Key definitions
- **Discovery:** finding a candidate number.
- **Verification:** HMRC confirms the number is registered (manual GOV.UK check).
- **Entity match:** the number belongs to *this* Companies House company.

A verified number is not automatically a correct match. A missing number does not mean the company is not registered.

## Debate topics

### 1. What happens if I point the checksum at HMRC's checker?

A nine-digit checksum is a useful filter, but it is not a discovery mechanism.
- **The filter:** in the checksum tests (EXP-005), random nine-digit strings passed the checksum at between 2% and 4%; the test asserts that range.
- **What is left:** across the 10⁹ possible nine-digit numbers, that still leaves roughly 20–40 million checksum-valid combinations (derived arithmetic). The brief puts national VAT registrations at about 2.18 million.

Passing the checksum does not establish that a number has ever been issued, is currently registered, or belongs to a particular company.

In principle, testing checksum-valid combinations against HMRC could identify registered numbers. In practice, this would be a poor discovery strategy:
- It would require a very large number of verification requests, most of them for numbers that were never issued.
- It would not solve company attribution on its own. Even when HMRC confirmed a number and I compared its registered name and postcode with Companies House, only 2 of 9 valid candidates were strict identity matches (EXP-023).
- It could create service-abuse, access-policy and operational problems, and it would turn a verification service into an enumeration mechanism. HMRC's API terms of use were not reviewed in this project (`docs/08_legal_governance_risk.md` §3).

I deliberately chose not to automate the GOV.UK checker (D-003). I verified the nine distinct candidate numbers found through discovery by hand, one lookup each, on 24 November 2026 (EXP-023). I would keep checksum validation as a local filtering step and use HMRC verification only for legitimately sourced candidates, subject to the applicable service terms and permissions.

### 2. How would I keep the dataset current?

A VAT dataset cannot be treated as a static snapshot. Companies incorporate, dissolve, change names and addresses, and register or deregister for VAT. Websites and published evidence also change.

I would maintain dated observations rather than simply overwrite records. Each candidate should retain:
- its source URL and observation date;
- its extraction date;
- its verification date and outcome;
- its attribution evidence and confidence classification.

The proof of concept already records some of this: source URL, fetch time, page hash, extraction method and evidence grade per candidate, plus check date and result in the verification register (`docs/07_scaling.md` §3). **The refresh process below is a proposal; none of it is implemented.**

A production refresh process could combine:
- Scheduled re-crawling of previously successful sources.
- Change detection on company websites and relevant public records.
- Re-verification of existing VAT candidates at defined intervals.
- Event-driven refreshes when company status or source evidence changes.
- A review queue for conflicting or ambiguous evidence.

A failed re-verification should not automatically mean that the company has never been registered. It could reflect deregistration, a temporary service failure or an identifier that has changed status. Historical observations should remain available, with their dates and status clearly distinguished from current records.

### 3. How would I know the dataset was wrong at scale without ground truth?

This is the central measurement problem. There is no complete reference dataset against which to calculate recall or a reliable population-wide false-positive rate.

I would use several complementary controls:
- Stratified manual audits across companies with different sizes, industries, website types and evidence strengths.
- Independent confirmation using permitted sources, not merely repeated extraction from the same website.
- Separate measurement of VAT validity and company attribution.
- Tracking of conflicting evidence, ambiguous matches and later reversals.
- Repeated audits of previously accepted records to measure stability over time.

The system should retain an explicit abstention category. The proof of concept already has one: AMBIGUOUS cases are never counted as correct (D-027). An uncertain match should not be converted into a confident identifier simply to increase coverage.

**What my sample shows:**
- All nine distinct candidate numbers were VALID on HMRC's checker, through manual GOV.UK checks, but only two achieved a strict company identity match. Three were mismatches and four remained ambiguous (EXP-023).
- Validity checks alone would not have revealed the seven cases without a strict match.
- The observed mismatch proportion among the nine candidates is **not** a population false-positive rate.
- Without ground truth for companies where no number was found, recall and false-negative rate cannot be measured either.

Production reporting should therefore show coverage, verification outcomes, attribution confidence, ambiguity and audit results separately.

### 4. Which sources would I not be comfortable using in a commercial product?

I would not assume that publicly accessible information is automatically suitable for commercial reuse.

I would exclude or require further review for:
- Sources whose terms prohibit the intended automated collection or commercial reuse.
- Websites that disallow crawling under the project's access policy.
- Personal or sensitive information that is unnecessary for company identification.
- Social media and weakly associated pages as standalone evidence of company identity.
- Data obtained through methods that bypass access controls or impose unreasonable load.
- Sources whose provenance, accuracy or reuse permissions cannot be established.

The distinction matters between discovering a candidate and having permission to retain, process and redistribute the evidence in a commercial dataset.

**Applied to this project's sources** (details in `docs/03_source_inventory.md`):

| Source | My position |
|---|---|
| Company websites (UK, and Germany EXP-024) | **Not production-approved yet.** Site terms of use, copyright and database rights were not reviewed. Pages excluded under the project’s robots.txt policy (54 UK companies in EXP-022; 1 German company) stay excluded. Candidates found only on pages with no association evidence (3 in EXP-022: 2 mismatches, 1 ambiguous) are not evidence of identity on their own |
| GOV.UK checker results | Used for evaluation only, **not resold as a dataset**. Production verification would need HMRC API access under terms not yet reviewed |
| VIES results | Confirm validity only. For the two German numbers checked, VIES returned no holder name or address, so they cannot be presented as identity confirmation |
| Social media | **Not collected by the pipeline**, which does not target social media platforms (out of scope: platform terms and personal data; D-010). In the manual exploratory review (EXP-021), social media pages were **encountered** for one company, but their URLs were **not recorded**, under the protocol's privacy rule, and no details from those pages were recorded. Not acceptable as standalone evidence of identity |
| Search-engine result pages | Not used. DuckDuckGo's terms forbid automated queries (EXP-007) |
| Companies House data | Open Government Licence v3.0, with attribution. The 400-company sample file is **not included** in this package, because it contains registered-office addresses, which for small companies can be a director's home. It is kept privately, and no sanitised publication copy of it has been made (`docs/privacy_review_checklist.md` §3.1) |
| Wikidata | CC0. Comfortable on licence grounds, though it contributed no websites for my sample (EXP-020) |
| Brønnøysund open data (Norway) | The NLOD licence and API terms are not yet re-checked. Records of sole proprietorships could be personal data |

Before production, every source would need a documented assessment of access conditions, licensing, permitted purposes, retention, privacy implications and attribution reliability. Where these remain unresolved, the source should not be treated as production-approved.

This is a preliminary product-risk assessment, not a legal opinion.

## Data licences
Contains public sector information licensed under the Open Government Licence v3.0 (Companies House). Wikidata content: CC0.
