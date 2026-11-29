# EXP-024 reproduction (separately implemented): how to run it

**What this is:** `src/vatdisc/germany_reproduction.py` is a **separately implemented reproduction** of the EXP-024 (Germany) extraction. It is implementation-independent (new code, run on the preserved HTML) but **not methodologically independent**: it reuses the same regex and classification rules as the original notebook code.
- **It is not the original EXP-024 extraction code.** ~~That code has not been recovered (docs/04, EXP-024).~~ *(Revised 2026-11-26)* Plausible original code has been recovered in the working Colab notebook `02_discovery_pipeline_013_rev5.ipynb` (cells 86, 89, 105 and 107). The exact notebook revision present when EXP-024 ran has not been verified.
- **Source:** cell 125 of Veronica's Colab notebook ~~`02_discovery_pipeline_013_rev5 (2).ipynb`~~ `02_discovery_pipeline_013_rev5.ipynb` *(filename corrected 2026-11-26)*, pasted into the TL conversation on 2026-11-24.
  - **Recovered notebook versus historical revision.** The *recovered notebook* is the current Drive copy of `02_discovery_pipeline_013_rev5.ipynb`, last saved on 25 November 2026 and inspected read-only on 26 November 2026. It contains this reproduction in cell 125 and the plausible original extraction code in cells 86, 89, 105 and 107. The *historical revision* is the version of that notebook that was present when EXP-024 ran. **It has not been verified.** No file named `02_discovery_pipeline_013_rev5 (2).ipynb` was found on Drive.
  - **Scope of the recovery (added 2026-11-26).** The recovered cells (86, 89, 105 and 107) contain candidate-extraction logic: the German identifier regex, the identifier classification rule, page fetching, and the writing of **separate per-company identifier evidence files** (cell 89 writes `identifier_evidence.json` for the pilot company; cell 107 writes one `<slug>_identifier_evidence.json` per remaining company). These per-company files are **not** the consolidated evidence file. **None of the four recovered cells writes `exp024_consolidated_evidence.csv`.** In the current notebook, the code that writes that file is in a later cell, cell 110, which is a separate, later step. Cell 110, and cells 106, 109, 111 and 112, which name other EXP-024 outputs, have not been exported or reviewed and are not counted as recovered. The recovery therefore supports plausible original **candidate-extraction logic**, not recovery of the **complete original EXP-024 pipeline**.
  - **Cell timestamps (added 2026-11-26).** Colab's execution metadata records the last runs of cells 86, 89, 105 and 107 at 18:07:21, 18:16:52, 18:18:36 and 18:20:01 UTC on 24 November 2026, before the EXP-024 report at 20:23 Bucharest time (18:23 UTC). This is **consistent with** the reported chronology, but it does **not prove** that these exact cells, with this exact code, were used in the EXP-024 run. The metadata records when a cell was last run; it does not show whether the cell's code was edited afterwards. The notebook was last saved on 25 November 2026. Drive lists a revision saved at 18:20:12 UTC on 24 November, but its content could not be downloaded through the available connector, so it could not be compared.
  - The TL did not have the notebook file, so the pasted text is taken as the authoritative copy of that cell.
  - Cells 123 and 124 (the earlier spot-check and full-sample comparison) were **not** supplied and are not packaged.
- **Why the module still says "independent" and "not recovered" (note added 2026-11-26).** `src/vatdisc/germany_reproduction.py` (sha256 `0e9d6e5d…d3d3`) is a hashed experiment artefact and is kept **unchanged**. Its header, and the `limitations` list it writes into `exp024_reproduction_manifest.json` (recorded sha256 `2de26080…ae6e`), say "independent reproduction" and "Original EXP-024 extraction code was not recovered". That wording was copied from notebook cell 125 and reflects what was known on 24 November 2026. It is superseded by this document and by docs/09 §3a. Changing the code would invalidate the recorded hashes. The output filename `exp024_independent_reproduction.csv` is likewise kept as recorded.

**What it does:**
- Scans every preserved `page_*.html` under `data/raw/germany/EXP-024/`, using BeautifulSoup text extraction and ~~one independent regex~~ the same regex as the recovered notebook cells, for `DE` + 9 digits, with an optional `-` + 5-digit suffix.
- Classifies a match as `W_IDNR` if it has the suffix, otherwise `UST_IDNR`. This is the same classification rule as in the recovered notebook cells.
- Compares the distinct identifiers with `data/derived/germany/EXP-024/exp024_consolidated_evidence.csv`.
- Writes a CSV and a manifest.

**What it does not do:**
- It does not establish legal validity, VAT registration or holder identity. The regex detects formats only; VIES validity is a separate manual check (docs/04).
- It does not cover anything beyond the preserved pages.
- It does not validate W-IdNr. extraction: no W-IdNr. occurs in those pages.

## Inputs and outputs

| | Path (relative to the repository root) |
|---|---|
| Input: preserved HTML (read only) | `data/raw/germany/EXP-024/**/page_*.html` |
| Input: original consolidated evidence (read only) | `data/derived/germany/EXP-024/exp024_consolidated_evidence.csv` |
| Output (default folder) | `data/derived/germany/EXP-024/reproducibility/exp024_independent_reproduction.csv` and `exp024_reproduction_manifest.json` |

**Existing outputs are never overwritten.**
- The recorded reproduction artefacts already sit in the default folder:
  - CSV sha256 `d272de8f…f1ad`;
  - manifest sha256 `2de26080…e6ae`.
- So a run with default settings **stops with an error** without writing anything.
- To rerun, write to a new folder with `--out-dir`, for example `data/derived/germany/EXP-024/reproducibility/rerun_<date>`.
- **Comparing reruns:**
  - On identical inputs the CSV should be byte-identical to the recorded one.
  - The manifest will differ, because it contains `created_utc`, so compare its fields, not its hash.
  - If `--out-dir` is outside the repository, the manifest's `output_csv` is an absolute path.

## Running it

**In Colab** (Drive mounted; `PROJECT_DIR` set as in Notebook 02):
```python
import sys; sys.path.insert(0, str(PROJECT_DIR / "src"))
from vatdisc.germany_reproduction import main
main(["--project-dir", str(PROJECT_DIR),
      "--out-dir", str(PROJECT_DIR / "data/derived/germany/EXP-024/reproducibility/rerun_YYYYMMDD")])
```

**From a shell at the repository root:**
```bash
PYTHONPATH=src python -m vatdisc.germany_reproduction --project-dir . \
  --out-dir data/derived/germany/EXP-024/reproducibility/rerun_YYYYMMDD
```

**Output:** it prints the same lines as the Colab cell: HTML PAGES, CANDIDATE OCCURRENCES, IDENTIFIER SETS MATCH, MISSING, ADDITIONAL, CSV SHA256, MANIFEST, MANIFEST SHA256.

**Expected on the preserved evidence** (as recorded in docs/04): 25 HTML files, 2 occurrences, identifier sets match, nothing missing, nothing additional.

## Regression test

```bash
python -m pytest -q tests_germany
```
> **Publication copy (2026-11-26):** `tests_germany/` is **not included** in this package. It contains the two identifiers as expected values and needs the preserved HTML pages, which are kept privately (D-010). The bullets below record what was run; they cannot be re-run from this package.
- **What it checks:** that `[USt-IdNr. withheld]` (BASF SE, `basf_se/page_04.html`) and `[USt-IdNr. withheld]` (Fraport AG, `page_01.html` in the Fraport folder) are extracted and classified `UST_IDNR`. Nothing is written.
- **What it is:** a narrow regression check on two known pages, **not** a test of general German identifier coverage.
- **Executed on the real preserved pages:** Veronica, Colab, 24 November 2026, `python -m pytest -q -rs tests_germany` → `2 passed in 5.58s`, exit code 0.
- **When it skips:** whenever the preserved HTML is absent. Raw page evidence is not committed (D-010).
  - To run it against the Drive copy, set `VATDISC_PROJECT_DIR` to the Drive repository.
- **Why it lives in `tests_germany/`, not `tests/`:**
  - Notebook 02 runs pytest on `tests/` and requires **exactly 141** passing tests.
  - pytest also collects subfolders of `tests/`, so a Germany test there would raise the count and stop the UK notebook.
  - The UK suite and its expected count of 141 are unchanged.

## Packaging changes from cell 125 (complete list)
1. The notebook globals `PROJECT_DIR`, `RAW`, `ORIGINAL` and `OUT` become function arguments.
   - The project directory comes from `--project-dir`, then `VATDISC_PROJECT_DIR`, then the repository layout.
   - The default relative paths are unchanged.
2. The body is split into `extract_rows()` (the unchanged loop; read only) and `run()` (the unchanged DataFrame, comparison, CSV and manifest code).
3. **New safety check:** `run()` refuses to write if the CSV or the manifest already exists. The cell overwrote silently. It also checks that the consolidated evidence file exists before reading it.
4. `output_csv` and the `input_html_sha256` keys are project-relative paths, as in the cell, when inside the project. Otherwise they are absolute; the cell would have raised `ValueError`.
5. The cell created the output folder before scanning; `run()` creates it after the checks.
6. The `limitations` list is moved to a module constant, with its text unchanged.
7. `main()` adds a command-line entry point that prints the cell's lines.

**Unchanged:**
- the regex (`PATTERN`) and its flags;
- whitespace removal and upper-casing;
- the `W_IDNR` / `UST_IDNR` rule;
- the file glob and sort order;
- the CSV columns;
- every manifest key and value definition.
