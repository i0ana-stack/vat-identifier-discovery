# 09 — Beyond the UK: Germany (in depth) and Norway

**Status 2026-11-24**
- **Germany: 🟡 PARTIAL** (Q1 refined, and its legal basis corrected to the current §18e UStG, 2026-11-24). Six findings are verified against official sources (desk research), plus **one small website experiment (EXP-024, §3a)**: 10 large listed companies, 2 USt-IdNr. candidates, **both VALID in VIES** (holder identity not returned). **Three research questions remain open** (§8). **Not fully assessed.**
- **Norway: 🟡 PRELIMINARY** (§9): a desk assessment with five verified findings, plus a **small technical prototype (EXP-025, §9.7)**. **Not fully assessed; not production-ready**; open questions in §9.5.

**Evidence labels used in this document**
- **[VERIFIED 2026-11-24]:** finding checked by Veronica against the cited official source (Sources, below).
- **[DESK NOTE 2026-11-20]:** earlier TL note from docs/00 §F; not re-checked in this pass.
- **[OPEN]:** unresolved research question.
- **[ASSESSMENT]:** TL analysis derived from the labelled facts; not tested.
- **[OBSERVED EXP-024]:** a result of the Germany website experiment, as reported by Veronica; the TL has not inspected the files (docs/04).

**No coverage percentages** are estimated for Germany. Nothing here claims that every German company must publish a VAT ID. EXP-024's 2/10 is a descriptive count in a convenience sample, not a coverage percentage.

**How the Germany evidence is organised:**
- **(A) Statutory and legal disclosure research:** §1–§2, and the legal basis in §3. Desk research, verified against official sources. Not legal advice.
- **(B) Technical website experiment:** §3a (EXP-024).
- **(C) Unverified assumptions and open questions:** the [ASSESSMENT] items in §3–§5 and §7, and the open questions in §8.

---

## 1. Germany: verified facts

| # | Fact | Label | Source |
|---|---|---|---|
| G1 | The **USt-IdNr.** (VAT identification number) is **issued separately by the BZSt** (Bundeszentralamt für Steuern) and is **distinct from the ordinary Steuernummer** (domestic tax number). | [VERIFIED 2026-11-24] | BZSt service description (S1) |
| G2 | **BZSt confirmation is a validation mechanism, not a discovery service.** It does not search from a company name to a German VAT ID. Its **qualified confirmation** returns **match / non-match** information on the details supplied; it **does not disclose the underlying company record**. | [VERIFIED 2026-11-24] | S1 |
| G3 | The **Unternehmensregister** provides official company-register entries and submitted documents. **It has not been established** that it offers a comprehensive, searchable VAT-ID dataset. | [VERIFIED 2026-11-24] (the "not established" part is an open point, Q2) | S2 |
| G4 | **VIES validates a supplied VAT number.** It is not a company-name search or discovery engine. | [VERIFIED 2026-11-24] | S3 |
| G5 | **§ 5(1) no. 6 DDG** requires relevant **commercial digital-service providers** to disclose their **USt-IdNr.** or **W-IdNr.** **when they possess one**. This gives a **useful but incomplete** website-based discovery route. | [VERIFIED 2026-11-24] | S4 |
| G6 | The **W-IdNr.** (Wirtschafts-Identifikationsnummer) starts with **DE plus nine digits** and has an **additional suffix**. It **must not be confused** with the USt-IdNr., and it **does not replace** the separately issued VAT ID. | [VERIFIED 2026-11-24] | S5 |

**Verification routes for VAT IDs in Germany (legal position corrected 2026-11-24 to the current §18e UStG).** There are three routes, and they must not be conflated:

| Route | Which VAT IDs | Who may use it | What it returns | Label |
|---|---|---|---|---|
| **BZSt confirmation of foreign VAT IDs (§18e Nr. 1 UStG)** | **Foreign** VAT IDs, issued by other EU member states | Entrepreneurs within the meaning of §2 UStG (S7). In practice, BZSt's service description adds a registered office in Germany and a valid German VAT ID (S1) | Simple: valid or not valid at the time of the query. Qualified: "agrees" / "does not match" on the details entered; the company data cannot be viewed (G2) | S7 (statute); S1 |
| **BZSt confirmation of German VAT IDs for operators (§18e Nr. 3 UStG)** | **German** VAT IDs of the supplying businesses that use the operator's interface (§25e(2) sentence 1) | **Only operators of electronic interfaces within the meaning of §25e(1) UStG** (S7). Per UStAE 18e.3 (S8), the operator must be **approved by the competent tax office**, **registered for tax in Germany** and **hold a valid German VAT ID** | The validity of the German VAT ID, and the name and address of the supplying business, confirmed on request (S7). UStAE calls this a qualified confirmation request (S8) | S7 (statute); S8 (BMF UStAE 18e.3; tax registration also corroborated by a secondary copy, S9) |
| **VIES** | EU VAT IDs, including German ones, supplied by the requester | General EU validation service (S3) | Validity of a supplied number. Whether it also returns name and address for **German** numbers is **open (Q1)**. *EXP-024: for 2 DE numbers it returned validity only, with name and address shown as `---`.* | G4; Q1 open |

- **No public German VAT-ID lookup or discovery service.**
  - The ordinary BZSt route covers foreign IDs only.
  - The only current route for German VAT IDs (§18e Nr. 3) is limited to qualifying operators, for their own supplying businesses.
  - The qualified confirmation returns match / non-match without disclosing the record.
- **An ordinary researcher, or this project, is not an eligible party** under §18e Nr. 3. The operator route is **not** a usable verification route here, and **not a public German VAT-ID lookup service**.
- **VIES is the general EU validation route to assess** for German VAT IDs. It is not assumed to be the only possible route. What it returns for German numbers is open (Q1).
- *Historical note (dated 2026-11-24):* BZSt's service description (S1, read on 2026-11-24) still describes a **warehousekeeper** route for German VAT IDs. **The current §18e text contains no such route:** No. 2 reads "(weggefallen)", repealed (S7). The warehousekeeper route is therefore **not part of the current legal position** in this document. Which former provision S1 reflects is not established here.
- *Superseded:* the 2026-11-20 desk note ("BZSt's confirmation service confirms **foreign** VAT IDs to holders of a **German** USt-IdNr.", source S6) is consistent with the ordinary route above, but incomplete, because it omitted the operator route for German IDs.

## 2. Identifiers that must not be confused

| Identifier | Issued by | Format | Role | Status in this project |
|---|---|---|---|---|
| **USt-IdNr.** (VAT ID) | BZSt | DE + 9 digits (docs/00 §F) | VAT identification number; the target identifier | G1 [VERIFIED]; format from the desk note |
| **Steuernummer** | Tax authorities (domestic) | Not documented here | Domestic tax number; **not** a VAT ID | G1 [VERIFIED] distinct |
| **W-IdNr.** (business ID) | Not stated in the verified findings (S5 is a BZSt public notice) | DE + 9 digits **+ five-digit distinguishing suffix** (official format; §5) | Business identification; coexists with the VAT ID and **does not replace** it | G6 [VERIFIED]; suffix length per §5 follow-up |
| Company-register number (Handelsregister / Unternehmensregister) | Register courts / register | Not researched | Company register entry; not a VAT ID | Format, uniqueness and access are open (Q2) |

## 3. Discovery feasibility (desk assessment; not tested)
- **Website route (G5).**
  - §5 DDG gives a **statutory reason** to expect a VAT ID on the websites of in-scope providers. For comparison, the UK has two separate provisions (controlling explanation: `docs/08_legal_governance_risk.md` §1.4):
    - **SI 2015/17 reg. 25** requires company websites to show the registered name, registration number and registered office, and **no VAT number**;
    - **SI 2002/2013 reg. 6(1)(g)** requires the VAT identification number to be accessible **only** for information-society-service providers carrying out an activity subject to VAT.

    Neither the UK nor the German provision means every company must publish a VAT number. How they apply in practice needs qualified review, and **website compliance has not been measured** in either country.
  - **The route is incomplete by construction.** The duty applies only to providers in scope of the DDG, and only to those that **possess** a USt-IdNr. or W-IdNr. A company without a website, outside the scope, or holding no such number will not appear.
  - **Compliance on real websites has not been measured.** No coverage figure is estimated. *(EXP-024, §3a: in 10 large listed companies, 2 labelled USt-IdNr. candidates were found. That is a descriptive observation, not a compliance measurement.)*
- **Registers (G3).** The Unternehmensregister holds official entries and documents. Whether it can serve as a **VAT-ID source** or as a **sampling frame** comparable to the Companies House bulk snapshot is **not established** (Q2).
- **Verifiers (G2, G4).** Neither BZSt confirmation nor VIES discovers VAT IDs; both need a number supplied first. **No official name-to-VAT-ID lookup has been identified.** This is the same structural problem as in the UK: the verifier only runs backwards.
- **Overall [ASSESSMENT]:** discovery in Germany is plausibly **better supported by law** on the website side than in the UK. It is not shown to be easier in practice, because neither compliance nor coverage has been measured, and no frame has been confirmed.

## 3a. Technical website experiment EXP-024 [OBSERVED EXP-024]
*This is a technical observation, kept separate from the legal research in §1–§3. It is not legal advice; no legal professional has reviewed this work (docs/08).*

**What was run:**
- 10 large German listed companies, a cross-sector **convenience sample** chosen before any VAT ID was looked up.
- The existing robots-aware fetcher and same-host legal-link finder were reused unchanged. Each homepage plus up to five legal pages was fetched.
- German-specific extraction kept the USt-IdNr. separate from the W-IdNr.
- **No checksum and no BZSt check.** Two manual VIES checks followed (below). Full record: docs/04, EXP-024.

**Observed:**
- **Homepages:** 6 HTTP 200 · 3 HTTP 403 (adidas, E.ON, Mercedes-Benz) · 1 not fetched because robots rules disallow it (SAP).
- **Pages:** 26 page attempts, 22 retrieved. The 4 unsuccessful attempts are the 3 HTTP 403 homepages and the SAP robots exclusion. SAP's robots.txt was fetched, and its rules disallowed access.
- **USt-IdNr. candidates: 2.**
  - BASF SE (`[USt-IdNr. withheld]`): labelled "Umsatzsteuer-Ident.-Nr" on its legal credits page.
  - Fraport AG (`[USt-IdNr. withheld]`): labelled "Umsatzsteuer-Identifikationsnummer" on its Impressum.
  - Both pages also name the legal entity, its seat and an HRB number.
- **W-IdNr.:** none detected. A follow-up search found no verifiable genuine W-IdNr. example either (§5).
- **Descriptive yield:** 2/10.

**What this supports [ASSESSMENT]:**
- At least some German Impressum and legal pages carry an **explicitly labelled** USt-IdNr. next to the entity's register details. That is consistent with G5.
- The reused UK fetching code works on German sites at this scale.

**What it does not support:**
- Any coverage or compliance rate for §5 DDG.
- Generalisation beyond 10 large listed companies.
- ~~Validity of the two numbers.~~ *(VIES validity checked afterwards; see below.)*
- Official attribution to the named entities.
- Any claim that a scalable German VAT-ID database can be built.
- A conclusion about the 8 companies without a candidate. Their outcomes were three different things: 403 refusal, robots policy, and no match on the pages fetched.

**Reproducibility limitation:** ~~**EXP-024's German identifier extraction implementation has not been preserved in the inspected repository artefacts.** The extraction was executed during the Colab experiment, but its original code has not been located in the saved notebook, package source, scripts or tests.~~ *(Revised 2026-11-26)* **Plausible original extraction code has been recovered** in the current working Colab notebook `02_discovery_pipeline_013_rev5.ipynb` (cells 86, 89, 105 and 107). **It has not been verified that this is the exact notebook revision that was present when EXP-024 ran**, so it is treated as plausible, not confirmed, original code. The two observations remain supported by preserved source-page evidence and evidence records. ~~However, the extraction logic cannot currently be independently rerun or unit-tested.~~ This is a reproducibility limitation, not evidence that the observed identifiers are incorrect. (Details in docs/04, EXP-024.)

**Scope of the recovery (added 2026-11-26).** The recovered cells (86, 89, 105 and 107) contain candidate-extraction logic: the German identifier regex, the identifier classification rule, page fetching, and the writing of **separate per-company identifier evidence files** (cell 89 writes `identifier_evidence.json` for the pilot company; cell 107 writes one `<slug>_identifier_evidence.json` per remaining company). These per-company files are **not** the consolidated evidence file. **None of the four recovered cells writes `exp024_consolidated_evidence.csv`.** In the current notebook, the code that writes that file is in a later cell, cell 110, which is a separate, later step. Cell 110, and cells 106, 109, 111 and 112, which name other EXP-024 outputs, have not been exported or reviewed and are not counted as recovered. The recovery therefore supports plausible original **candidate-extraction logic**, not recovery of the **complete original EXP-024 pipeline**.

**Cell timestamps (added 2026-11-26).** Colab's execution metadata records the last runs of cells 86, 89, 105 and 107 at 18:07:21, 18:16:52, 18:18:36 and 18:20:01 UTC on 24 November 2026, before the EXP-024 report at 20:23 Bucharest time (18:23 UTC). This is **consistent with** the reported chronology, but it does **not prove** that these exact cells, with this exact code, were used in the EXP-024 run. The metadata records when a cell was last run; it does not show whether the cell's code was edited afterwards. The notebook was last saved on 25 November 2026. Drive lists a revision saved at 18:20:12 UTC on 24 November, but its content could not be downloaded through the available connector, so it could not be compared.

**Reproducibility follow-up: separately implemented reproduction (2026-11-24) [OBSERVED EXP-024]:**
- A **separately implemented** reproduction test scanned the **25 preserved HTML files**. It found 2 occurrences and 2 distinct identifiers: BASF SE `[USt-IdNr. withheld]` and Fraport AG `[USt-IdNr. withheld]`, both classified as USt-IdNr. *(Revised 2026-11-26: ~~independently written~~ it reuses the **same regex and classification rules** as the recovered notebook cells, so it is implementation-independent but **not methodologically independent**.)*
- The set **matches the original consolidated evidence exactly** (0 missing, 0 additional), and both source pages' hashes match the original metadata.
- **What this means:** the two observations are reproducible from the preserved HTML.
- **What it does not mean:**
  - ~~It is **not** a recovery of the original extraction code, which is still unlocated.~~ It is **not** the original extraction code. *(Revised 2026-11-26: plausible original code has since been recovered in the working notebook; its exact historical revision is not verified. See the limitation above.)* *(The separately implemented reproduction code is now preserved as `src/vatdisc/germany_reproduction.py`, with a narrow two-page regression test in `tests_germany/`, **run successfully on the real preserved pages on 24 November 2026 (2 passed)**; see docs/04 and `docs/germany_exp024_reproduction.md`. The test covers these two pages only, not general coverage, W-IdNr. handling or holder identity.)*
  - It is **not** an independent check of the extraction method. Because it reuses the same regex and classification rules, any blind spot in those rules would be shared. Agreement shows that the result is reproducible from the preserved pages, not that the method is correct or complete. *(Added 2026-11-26.)*
  - It says nothing about full-web coverage, completeness or representativeness.
  - It does not test W-IdNr. classification (none is present).
  - It does not change the verification position: **VIES-valid, holder identity unconfirmed**.
- **Page count reconciled:** the 25 preserved HTML files are 22 HTTP 200 pages plus 3 saved HTTP 403 response bodies. The SAP robots-disallowed attempt has a metadata record (status `None`) but no HTML file (docs/04).

**Manual VIES validation (2026-11-24) [OBSERVED EXP-024]:**
- Both candidates were checked by hand in the European Commission VIES interface:
  - **BASF SE, `[USt-IdNr. withheld]`: VALID** (consultation `[request ID withheld]`);
  - **Fraport AG, `[USt-IdNr. withheld]`: VALID** (consultation `[request ID withheld]`).
- Both returned Member State DE, with **name `---` and address `---`**.
- **VAT validity and company identity are separate results:**
  - **Validity: confirmed** by VIES for both numbers, at the time of checking.
  - **Holder identity: not confirmed.** VIES returned no name or address, so it does not show that the numbers belong to BASF SE and Fraport AG. That link rests on the website evidence alone. No UK-style name and postcode comparison was possible.
- Evidence: `data/verification/germany/EXP-024/exp024_vies_manual_checks.csv` (sha256 `41a16cf7…58d7`; full record in docs/04).

## 4. Verification and attribution risks
- **Validity is not attribution.** UK evidence from EXP-023: all 9 candidate numbers were HMRC-VALID, but only **2/9** strictly matched the target company on name and postcode. In the UK, that attribution check was possible **because the HMRC checker returns the registered name and address**.
- **[ASSESSMENT] The German position may be weaker for attribution.**
  - VIES validates a supplied number (G4); whether it returns name and address for German numbers is **open (Q1)**. *(EXP-024: in 2 checks it returned neither, §3a.)*
  - The BZSt qualified confirmation returns **match / non-match** without disclosing the record (G2). For German numbers, the only current BZSt route is §18e Nr. 3, which is limited to qualifying electronic-interface operators (§1, verification routes). So **it is not available to this project** as an attribution check.
  - If VIES does not return the registered name and address for German numbers (Q1), the UK-style name-and-postcode comparison is **not directly available** to an ordinary researcher. Attribution would then rest on website association evidence, whose limits EXP-023 illustrates.
- **Other attribution risks (not researched):**
  - an Impressum naming an operator, agency or parent rather than the target entity;
  - several legal entities on one site;
  - VAT-group arrangements, whose German treatment has not been researched here.

## 5. Identifier-confusion risks for extraction [ASSESSMENT]
- **W-IdNr. captured as a VAT ID (G6).**
  - A naive pattern such as `DE` + 9 digits would also match the first part of a W-IdNr.
  - An extractor must recognise the W-IdNr. suffix and its label, and must **never** treat a W-IdNr. as a USt-IdNr.
  - ~~How the W-IdNr.'s nine digits relate to any USt-IdNr. held by the same business is **not established here**. Do not assume they are equal.~~ *(Refined 2026-11-24; see the follow-up block below.)* The relationship is documented **only for the historical transition** (S5); for other businesses it is **not established**, so do not assume the digits are equal.

**W-IdNr. follow-up research (2026-11-24), as reported by Veronica:**
- **(A) Official format evidence** [VERIFIED 2026-11-24, BZSt sources S5, S14, S15]:
  - The W-IdNr. is **`DE` + nine digits + a five-digit distinguishing suffix**.
  - The official published example (`DE123456789-00001`) is **illustrative only**. It is not a verified identifier of any real company, and is **never** used as one in this project.
  - The W-IdNr. and the USt-IdNr. **coexist**: the W-IdNr. does **not** replace the USt-IdNr. (consistent with G6).
  - **Historical transition rule** (statutory/administrative, from the official public notice, S5): a USt-IdNr. issued **by 30 November 2024** corresponded to a W-IdNr. **from 3 December 2024**, formed by appending the suffix **`-00001`**.
    - This is a **documented administrative rule**, not an empirical observation. No real W-IdNr. was observed in this project.
- **(B) Real-world extraction evidence: none.**
  - EXP-024 detected **0** W-IdNr. on the pages it fetched (§3a).
  - A further search for **publicly disclosed, genuine company W-IdNr. examples** found **no verifiable real-world identifier**. This is a negative search result, not evidence that no company publishes one.
  - The USt-IdNr./W-IdNr. separation has therefore **not been empirically validated** on a real W-IdNr.
  - ~~The original EXP-024 extraction code has not been preserved (§3a), so it cannot be retested either. **It has not been reconstructed.**~~ *(Revised 2026-11-26)* Plausible original EXP-024 extraction code has been recovered, but its exact historical revision is not verified (§3a). Neither it nor the separately implemented reproduction, which uses the same rules, has been tested on a real W-IdNr.
- **Implication [ASSESSMENT]:**
  - The five-digit suffix is the documented feature that tells a W-IdNr. apart from a USt-IdNr., which has no suffix.
  - For businesses covered by the documented historical transition rule, the W-IdNr. retains the nine-digit base of the corresponding USt-IdNr. and adds the suffix `-00001`. Consequently, a parser that extracts only the nine-digit base could recover the same numeric portion while incorrectly classifying the identifier type. This inference is limited to the documented transition cohort and does not establish a general relationship for other businesses. No real-world W-IdNr. extraction has been empirically validated in EXP-024.
  - Any future extractor should be tested on genuine examples once they can be found and verified.
- **Open question, refined:**
  - **Historical transition rule: documented** (S5).
  - **General reconstruction of a W-IdNr. from a USt-IdNr. for all businesses: not established.**
  - **Real-world extraction and empirical validation: OPEN.**
- **Steuernummer near the VAT ID (G1).** Impressum pages can list several numbers. Extraction should rely on the VAT-ID label and the `DE` + 9-digit form, never on the Steuernummer.
- **Register numbers (§2).** They carry a different meaning. They may be useful as association evidence, as the company number is in the UK, but this has not been researched.
- **No checksum confirmed yet.** Unlike the UK VRN (EXP-005), **no German VAT-ID check-digit rule has been confirmed** from an official source in this project.

## 6. UK vs Germany

| Dimension | UK (this project) | Germany | Evidence status (DE) |
|---|---|---|---|
| VAT identifier | VRN, GB + 9 digits, checksum validated (EXP-005) | USt-IdNr., DE + 9 digits; check digit not confirmed | G1 verified; format from the desk note |
| Confusable identifiers | EORI (GB + VRN + 000); company number | Steuernummer; **W-IdNr. (DE + 9 digits + five-digit suffix)**; register numbers | G1 and G6 verified |
| Free population frame | Companies House bulk snapshot (EXP-001, EXP-004) | Unternehmensregister entries and documents; suitability as a frame **not established** | G3; Q2 open |
| Website disclosure duty | Name, registration number and registered office (SI 2015/17 reg. 25; no VAT number). VAT number only for information-society-service providers with a VAT-able activity (SI 2002/2013 reg. 6(1)(g)). See docs/08 §1.4 | **USt-IdNr. or W-IdNr., when held, for in-scope providers (§5(1) no. 6 DDG)** | G5 verified |
| Discovery route | Website route measured: weighted candidate discovery yield ≈ 1.684% (EXP-022) | Website route plausible; **not measured** at population level. EXP-024: 2/10 large listed companies with a labelled USt-IdNr. candidate (convenience sample; not validated) | Assessment, plus one descriptive experiment |
| Verification | GOV.UK checker: validity plus registered **name and address** (EXP-023) | VIES: the general EU route to assess (returned data for DE numbers open). BZSt: ordinary route for **foreign** IDs only; German IDs only for qualifying electronic-interface operators (§18e Nr. 3). Neither is a public lookup | G2 and G4 verified; S7 and S8 cited; Q1 open |
| Attribution support | Name and postcode comparison possible (EXP-023: 2 MATCH, 4 AMBIGUOUS, 3 MISMATCH) | Possibly weaker: in 2 VIES checks (EXP-024) no name or address was returned, so no name and postcode comparison was possible | Assessment, plus 2 observations |

## 7. Would the pipeline survive the move? [OPEN Q3, assessment only]
- **Likely to transfer (untested):** domain discovery, polite fetching and robots handling (D-020), candidate extraction architecture, the association-evidence concept (D-017), and provenance and logging.
- **Would need rebuilding:**
  - discovery of German legal pages (the Impressum);
  - DE extraction patterns with W-IdNr. and Steuernummer exclusion;
  - German association signals (which register details an Impressum carries is to be confirmed);
  - the verification module (Q1);
  - the sampling frame (Q2).
- ~~**No German sample has been drawn or run.**~~ *(Update 2026-11-24: EXP-024 ran the reused fetcher on a 10-company convenience sample, §3a. No probability sample has been drawn; German association signals and verification were not built.)*

## 8. Open research questions (Germany assessment not complete)
1. **Q1: verification routes and returned data (refined 2026-11-24).**
   - **(a) §18e Nr. 1 UStG:** confirmation of **foreign** EU VAT IDs (S7; practical conditions in S1). **Settled:** it is not a route for German numbers.
   - **(b) §18e Nr. 3 UStG:** confirmation of **German** VAT IDs, only for qualifying operators under §25e(1) UStG. They must be approved by the competent tax office, registered for tax in Germany and hold a valid German VAT ID (S7, S8).
     - **Settled:** this is not public and **not usable by this project**.
     - No. 2 is repealed; the warehousekeeper route is historical only (§1 note).
   - **(c) VIES:** the general EU validation route to assess for German VAT IDs. **Open:** does it return the registered name and address for German numbers, or validity only? Is any restriction relevant?
     - *Observed (EXP-024, 2026-11-24):* for 2 German numbers, VIES returned **VALID** with name and address shown as `---`. This is two observations, not a general rule. Whether German numbers ever return name or address, and why, is **still open**.
   - **Conclusion so far:** **no public German VAT-ID lookup or discovery service** has been identified. Verification of a *supplied* German number for this project depends on (c).
2. **Q2: register access and frame.**
   - What access, terms and bulk options does the Unternehmensregister (and the Handelsregister) offer?
   - Does any official, searchable VAT-ID dataset exist?
   - Is there a usable sampling frame comparable to the Companies House snapshot?
3. **Q3: pipeline portability.**
   - Would the UK pipeline work for Germany with the changes in §7?
   - This needs at least a design check, ideally a small German pilot.
   - *(EXP-024, partial evidence: the fetching and legal-link components worked on German sites at a scale of 10 companies. Association grading, verification and a sampling frame were not tested. Q3 remains open.)*

**Lower-priority unknowns** (not among the three):
- §5 DDG compliance on real German websites (only EXP-024's 10-company convenience observation; no rate);
- the German VAT-ID check-digit rule;
- VAT-group attribution;
- whether the Impressum register details can serve as association evidence.

## 9. Norway: the "barely discovered" case (PRELIMINARY desk assessment; not tested)
**Status 2026-11-24: 🟡 PRELIMINARY.** Five findings are verified against primary sources by Veronica [VERIFIED 2026-11-24]. ~~No API call, download or test has been run.~~ *Update:* a small technical prototype was later run (**EXP-025**, §9.7). No coverage rate, currentness figure or accuracy is claimed.

### 9.1 Verified facts

| # | Fact | Source |
|---|---|---|
| N1 | Every enterprise registered in **Enhetsregisteret** receives a **nine-digit organisation number**. **If it is registered in the VAT Register, its VAT number is the same organisation number.** The organisation number uses **modulus 11**. | S10 (Brønnøysundregistrene) |
| N2 | Websites and business documents must show the **business name and organisation number**. If the business is VAT-registered, **"MVA" follows the organisation number**. **"NO" may be prefixed** for international correspondence. | S12 (Altinn) |
| N3 | Brønnøysundregistrene's **open-data API** supports entity search, individual entity retrieval, and **JSON/CSV/XLSX downloads**. It exposes **`registrertIMvaregisteret`** as a filter and field. | S11 (API documentation) |
| N4 | The public API distinguishes **main entities (`enheter`)** from **sub-entities (`underenheter`)**. | S11 |
| N5 | The underlying **Merverdiavgiftsregisteret** (VAT Register) dataset is marked **non-public** on data.norge.no. Its Data.altinn.no API requires an **authenticated business, an API key and approval**. Its described fields include organisation number, names, addresses, active and historical status, **joint registrations** and registration dates. | S13 (data.norge.no) |

**Two things are kept distinct:**
- **Public:** the API's **VAT-registration indicator** (`registrertIMvaregisteret`) on Enhetsregisteret entities (N3).
- **Restricted:** the **VAT Register itself**, with history, joint registrations and registration dates (N5).

**The public API does not expose the full VAT register.**

### 9.2 Why Norway may support a register-first strategy [ASSESSMENT]
- **In the UK, the VAT number is not derivable from the company number.** It has to be *found*, on websites in this project. Then it has to be *verified* with HMRC and *attributed* by comparing name and postcode. EXP-022 and EXP-023 show that each step loses or blurs cases.
- **In Norway, for a VAT-registered entity, the VAT number *is* the organisation number (N1).**
  - The organisation number is already known from the register entry.
  - The public API carries a VAT-registration indicator (N3).
  - A register-first pipeline could therefore **derive** a candidate VAT identifier ("organisation number + MVA", optionally "NO" + …, N2) for every entity whose indicator is set, **without any web crawling**.
- **Attribution becomes identifier identity, not name and postcode matching.** The candidate VAT number and the target entity share the same identifier, so the UK problem (EXP-023: 9/9 HMRC-valid, only 2/9 strict name and postcode matches) **largely disappears for main entities**. The exceptions are in §9.4.
- **Website evidence becomes a cross-check, not the discovery route.** The Altinn display rule (N2) would let a crawler corroborate "organisation number + MVA" on a site, but it is not needed to find the number.
- **This is a hypothesis.** It holds only if the indicator is reliable and current, and if the entity types of interest are covered. None of this is tested (§9.5).

### 9.3 Verification for an ordinary researcher [ASSESSMENT]
- **Full VAT-register detail is restricted (N5).** The Data.altinn.no API needs an authenticated business, an API key and approval. This project has none of these, and C3 rules out new accounts or keys. This mirrors the restricted German route (§1, §18e Nr. 3): **an official, detailed source exists but is not public.**
- **What is public is the indicator (N3).** It is official register data, but it is an indicator on an entity record, not a per-number confirmation service like the GOV.UK checker.
  - Whether it shows **current** status only, and how quickly it updates, is open (§9.5).
- **VIES coverage of Norwegian numbers is not established.** Norway is outside the EU. This remains [TO CONFIRM].

### 9.4 Attribution and identifier risks [ASSESSMENT]
- **Main entities vs sub-entities (N4).** A sub-entity record must not be treated as the VAT-registered legal entity without checking how the indicator and the VAT number relate to it. This is open (§9.5).
- **Joint registrations (N5).** The VAT Register describes joint registrations. How they show up in the public indicator, and which organisation number is the VAT number in that case, is open. This is a potential attribution risk comparable to UK VAT groups.
- **Format variants (N2).** "123456789 MVA", "NO 123456789 MVA" and spacing variants must be normalised to the nine-digit organisation number. The modulus 11 check digit (N1) can filter mistyped numbers. That check is a filter, not verification, as with the UK checksum (EXP-005).
- **Not interchangeable with UK or German identifiers.** The Norwegian VAT number is an organisation number with a suffix. The UK VRN and the German USt-IdNr. are separately issued numbers.

### 9.5 Open questions (Norway)
1. **Entity-type coverage.** Which legal forms and entity types are in Enhetsregisteret and carry the indicator? Does the population match the one a customer would need?
   - *Privacy:* if records of sole proprietorships are included, they may be personal data (GDPR). This is to be assessed.
2. **Currentness.** What do the indicator's semantics and update cadence look like? Does it reflect current registration only, and is any history or date available publicly?
3. **Joint registrations.** How are joint VAT registrations represented in the public data, and which number is the VAT number?
4. **Branches and sub-entities (`underenheter`).** How do they relate to the main entity's VAT registration and number? *(EXP-025: in 3 of 5 VAT-registered sub-entities the parent's indicator was false. The relationship is still unresolved.)*
5. **Foreign entities.** How are foreign businesses registered in Norway represented, and what is their VAT number?
6. **VIES.** Does VIES cover Norwegian numbers at all, given Norway is outside the EU?
7. **Licence and terms for commercial reuse** of the open data. The 2026-11-20 desk note says NLOD; this has not been re-checked in this pass.
8. **Public field list.** What exactly does the public entity record contain beyond the indicator (to confirm against S11)?

~~*STRETCH, not done:* a small £0 API pull (for example 20 entities, within the API's terms) to check the indicator and these fields. No such test has been run.~~ *Done as EXP-025 (§9.7), 60 records; questions 1–3 and 5–8 remain open.*

### 9.6 UK vs Germany vs Norway [ASSESSMENT]

| Dimension | UK (tested PoC) | Germany (partial desk research) | Norway (preliminary desk research) |
|---|---|---|---|
| VAT ID vs company identifier | Separate (VRN vs company number) | Separate (USt-IdNr. vs register numbers; beware Steuernummer and W-IdNr.) | **Same number:** VAT number = organisation number (N1) |
| Main discovery route | Websites (EXP-022) | Websites, with a stronger legal disclosure duty (§5 DDG) | **The register** (public indicator, N3); websites as a cross-check (N2) |
| Public verification | GOV.UK checker, which returns name and address | VIES: validity only in 2 checks (EXP-024; no name or address); BZSt routes restricted | Public indicator only; full VAT Register restricted (N5); VIES coverage open |
| Attribution | Name and postcode comparison; hard (EXP-023: 2/9 strict matches) | Possibly harder: VIES returned no name or address in 2 checks (EXP-024) | **Identifier identity** for main entities; open for sub-entities and joint registrations |
| Discovery cost driver | Crawling, manual verification and attribution review | Similar to the UK, plus German-specific extraction rules | **Bulk download or API calls**, with little crawling (hypothesis; no cost measured) |
| Monitoring | Re-crawl and re-verify; websites go stale | Similar to the UK | **Periodic register snapshots and diffs of the indicator** (hypothesis); history and dates restricted |
| Evidence status | EXP-022 and EXP-023 | 6 verified findings, plus a **small website experiment (EXP-024; 2/10, both VIES-valid, holder identity unconfirmed)**; Q1–Q3 open | 5 verified findings, plus a **small API prototype (EXP-025)**; §9.5 open; **not fully assessed** |

**Implication for prioritising markets [ASSESSMENT].** The brief asks which markets are "barely discovered". Norway is a candidate, because the VAT number is derivable from a public register identifier. Markets of this kind are probably cheapest to cover and easiest to attribute, so they are natural early targets once the open questions are resolved and a small test confirms the indicator. Markets like the UK, where the number must be found on the web and attributed by name and postcode, carry the highest discovery and attribution cost. Germany sits between them: its legal disclosure duty is stronger, but its public verification is weaker. **This ranking is a hypothesis built from desk research, not a measured result.**

### 9.7 Technical prototype EXP-025 (verified API observations, small scale)
**Verified API observations (EXP-025, as reported by Veronica; artefacts listed in docs/04):**
- Filtering main entities on `registrertIMvaregisteret=true` returned an API-reported count of **409,095**. **50** were extracted.
- The sub-entity query returned **5** results, all extracted, and all **5** parent lookups succeeded.
- **60** records, **60** unique organisation numbers, **all nine digits and passing modulus 11** (N1), with no missing core fields.
- **3 of the 5** VAT-registered sub-entities have a parent whose VAT indicator is **false**; **2** have a parent whose indicator is **true**.

**What this supports [ASSESSMENT].** The public API mechanics needed for a register-first approach work at prototype scale (§9.2): filtering on the indicator, separating main from sub-entities, resolving parent links, and producing well-formed identifiers.

**What remains hypothesis or open:**
- **Coverage.** 409,095 is the API's own filtered count, not audited coverage. The 50 main entities are not a random sample.
- **Registration status.** It is register-reported; the modulus-11 check shows well-formed numbers, not VAT registration.
- **Sub-entity attribution (Q4).** The parent and sub-entity indicators can differ (3 of 5 cases). VAT attribution cannot be inherited from the parent, and which number is the VAT number is unresolved.
- **Unchanged open questions:** currentness, joint registrations, foreign entities, VIES and reuse terms (§9.5).

## Sources
**Verified by Veronica, 2026-11-24:**
- **S1:** BZSt, *Gültigkeit einer Umsatzsteuer-Identifikationsnummer nach § 18e UStG* (service description): https://online.portal.bzst.de/SharedDocs/Leistungsbeschreibung/EN/gueltigkeit_einer_umsatzsteuer-identifikationsnummer_nach_18_e_UStG.html. *Re-checked by the TL on 2026-11-24:* foreign IDs for German-registered entrepreneurs with a VAT ID; German IDs only for warehousekeepers; the qualified confirmation returns "agrees" / "does not match" only. **Electronic-interface operators are not mentioned on this page, and its warehousekeeper route is not in the current §18e text (S7)**, so this page may not reflect the current law.
- **S2:** Unternehmensregister: https://www.unternehmensregister.de/en
- **S3:** Your Europe, *Check a VAT number (VIES)*: https://europa.eu/youreurope/business/finance-and-tax/vat/check-vat-number-vies/index_en.htm
- **S4:** § 5 DDG (gesetze-im-internet.de): https://www.gesetze-im-internet.de/ddg/__5.html
- **S5:** BZSt, public notice on the W-IdNr. (Bundessteuerblatt 2024). Source of the five-digit suffix format and the transition rule (§5): https://www.bzst.de/SharedDocs/Downloads/DE/WIdNr/oeffentliche_bekanntmachung_widnr.pdf?__blob=publicationFile&v=1

**Germany W-IdNr. sources added 2026-11-24 (supplied by Veronica; see also S5):**
- **S14:** BZSt, *FAQ zur Wirtschafts-Identifikationsnummer*: https://www.bzst.de/DE/Unternehmen/Identifikationsnummern/Wirtschafts-Identifikationsnummer/FAQ/faq_widnr.html
- **S15:** BZSt, announcement of the introduction of the W-IdNr.: https://www.bzst.de/SharedDocs/Downloads/DE/Presse/20241104_einfuehrung_widnr.pdf?__blob=publicationFile&v=3

**Earlier desk source, 2026-11-20, not re-checked:**
- **S6:** BZSt, *Confirmation of VAT identification numbers*: https://www.bzst.de/EN/Businesses/VAT/OSS_non_Union/Confirmation_VAT_Registration_Numbers/Confirmation_VAT_Registration_Numbers_node.html (basis of the superseded 2026-11-20 desk note).
- **S7:** § 18e UStG, *Bestätigungsverfahren*, current official text (gesetze-im-internet.de): https://www.gesetze-im-internet.de/ustg_1980/__18e.html. No. 1: foreign VAT IDs, confirmed to entrepreneurs within the meaning of §2; No. 2: "(weggefallen)"; No. 3: German VAT IDs, confirmed to operators within the meaning of §25e(1).
  - *Access note:* on 2026-11-24 the TL could not open this page directly (the site's robots.txt was unreachable). This wording was read from search-result extracts of the same page. Veronica supplied the reference.
- **S8:** BMF, *Umsatzsteuer-Anwendungserlass*, section **18e.3** (page 743, version of 19 December 2025): https://www.bundesfinanzministerium.de/Content/DE/Downloads/BMF_Schreiben/Steuerarten/Umsatzsteuer/Umsatzsteuer-Anwendungserlass/Umsatzsteuer-Anwendungserlass-31-12-2025.pdf?__blob=publicationFile&v=2
  - *Access note:* supplied and read by Veronica. The TL could not open the PDF (robots.txt unreachable). The three eligibility conditions (approval by the competent tax office, tax registration in Germany, a valid German VAT ID) are recorded from her reading. The tax-registration condition is also corroborated by S9.
- **S9 (secondary, corroboration only):** Haufe, *UStAE 18e.3 Bestätigungsverfahren für Betreiber elektronischer Schnittstellen im Sinne von § 25e Abs. 1 UStG*: https://www.haufe.de/id/norm/umsatzsteuer-anwendungserlass-18e3-bestaetigungsverfahren-fuer-betreiber-elektronischer-schnittstellen-im-sinne-von-25e-abs-1-ustg-HI7554985_p18e.3.html

**Norway, verified by Veronica, 2026-11-24:**
- **S10:** Brønnøysundregistrene, *About the organisation number*: https://www.brreg.no/en/about-us-2/our-registers/about-the-central-coordinating-register-for-legal-entities-ccr/about-the-organisation-number/
- **S11:** Brønnøysundregistrene, *Enhetsregisteret API documentation*: https://data.brreg.no/enhetsregisteret/api/dokumentasjon/en/index.html
- **S12:** Altinn, *Required information regarding the company on websites and business documents*: https://info.altinn.no/en/start-and-run-business/running-business/legal-and-regulatory-requirements2/required-information-regarding-the-company-on-websites-and-business-documents/
- **S13:** data.norge.no, *Merverdiavgiftsregisteret*: https://data.norge.no/en/datasets/afce6852-e209-3f43-a04d-804d9146d1f2/merverdiavgiftsregisteret
