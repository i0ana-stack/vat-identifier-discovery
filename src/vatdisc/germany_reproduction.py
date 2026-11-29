"""EXP-024 independent extraction reproduction (Germany).

THIS IS THE INDEPENDENT REPRODUCTION IMPLEMENTATION. IT IS NOT THE ORIGINAL
EXP-024 EXTRACTION CODE. The original EXP-024 extraction implementation has not
been recovered (docs/04_experiment_log.md, EXP-024).

Source: cell 125 of Veronica's Colab notebook `02_discovery_pipeline_013_rev5 (2).ipynb`,
as pasted into the TL conversation on 2026-11-24. The TL did not have the notebook
file itself, so it could not compare this text with the cell.

The extraction logic, regex, normalisation, classification, comparison, CSV columns
and manifest keys are kept exactly as in that cell. Packaging changes, listed in
docs/germany_exp024_reproduction.md:
  1. The notebook globals (PROJECT_DIR, RAW, ORIGINAL, OUT) become function
     arguments, resolved from --project-dir, VATDISC_PROJECT_DIR or the repository
     layout. The default paths are the same as in the cell.
  2. The body is split into extract_rows() (read-only) and run() (writes the
     outputs), so tests can extract without writing anything.
  3. run() refuses to write if either output file already exists. The cell
     overwrote silently. Use --out-dir to write a fresh copy elsewhere.
  4. The output_csv path in the manifest is project-relative when the output is
     inside the project. Otherwise it is absolute; the cell would have raised an
     error.
  5. A main() command-line entry point. It prints the same lines as the cell.

What this is and is not:
- The regex detects identifier formats. It does not establish legal validity,
  VAT registration or ownership.
- It only covers the preserved HTML pages.
- It does not validate W-IdNr. extraction: no W-IdNr. occurs in those pages.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup

RAW_REL = Path("data/raw/germany/EXP-024")
ORIGINAL_REL = Path("data/derived/germany/EXP-024/exp024_consolidated_evidence.csv")
OUT_REL = Path("data/derived/germany/EXP-024/reproducibility")
CSV_NAME = "exp024_independent_reproduction.csv"
MANIFEST_NAME = "exp024_reproduction_manifest.json"

# Unchanged from cell 125.
PATTERN = re.compile(
    r"(?<![A-Z0-9])DE\s?\d{9}(?:-\d{5})?(?![A-Z0-9-])",
    re.IGNORECASE
)

LIMITATIONS = [
    "Original EXP-024 extraction code was not recovered.",
    "This is an independent reproduction, not a rerun of original code.",
    "Regex detects identifier formats, not legal validity or ownership.",
    "Only preserved HTML pages were tested.",
    "The reproduction does not validate W-IdNr. extraction."
]


def default_project_dir() -> Path:
    """--project-dir is resolved by main(). Otherwise VATDISC_PROJECT_DIR, otherwise the repository root."""
    env = os.environ.get("VATDISC_PROJECT_DIR")
    if env:
        return Path(env)
    return Path(__file__).resolve().parents[2]   # src/vatdisc/<this file> -> repository root


def _rel(path: Path, project_dir: Path) -> str:
    try:
        return str(path.relative_to(project_dir))
    except ValueError:
        return str(path)


def extract_rows(project_dir: Path, raw_dir: Path | None = None):
    """Read-only extraction (cell 125 loop, unchanged). Returns (html_files, rows, input_hashes)."""
    project_dir = Path(project_dir)
    raw = Path(raw_dir) if raw_dir is not None else project_dir / RAW_REL
    rows = []
    input_hashes = {}

    html_files = sorted(raw.rglob("page_*.html"))

    for path in html_files:
        content = path.read_bytes()
        input_hashes[_rel(path, project_dir)] = (
            hashlib.sha256(content).hexdigest()
        )

        text = BeautifulSoup(content, "html.parser").get_text(" ", strip=True)

        for match in PATTERN.finditer(text):
            identifier = re.sub(r"\s+", "", match.group()).upper()

            rows.append({
                "company_folder": path.parent.name,
                "page": path.name,
                "identifier": identifier,
                "identifier_type": (
                    "W_IDNR" if re.search(r"-\d{5}$", identifier)
                    else "UST_IDNR"
                ),
            })
    return html_files, rows, input_hashes


def run(project_dir: Path, out_dir: Path | None = None) -> dict:
    """Run the reproduction, write the CSV and the manifest, and return the manifest.

    Refuses to overwrite: if either output file exists in out_dir, nothing is written.
    """
    project_dir = Path(project_dir)
    original = project_dir / ORIGINAL_REL
    out = Path(out_dir) if out_dir is not None else project_dir / OUT_REL
    results_path = out / CSV_NAME
    manifest_path = out / MANIFEST_NAME

    existing = [str(p) for p in (results_path, manifest_path) if p.exists()]
    if existing:
        raise FileExistsError(
            "refusing to overwrite existing reproduction outputs: "
            + ", ".join(existing)
            + ". Pass --out-dir to write a fresh copy elsewhere.")
    if not original.is_file():
        raise FileNotFoundError(f"original consolidated evidence not found: {original}")

    html_files, rows, input_hashes = extract_rows(project_dir)
    out.mkdir(parents=True, exist_ok=True)

    new = pd.DataFrame(rows)
    old = pd.read_csv(original)

    new_ids = sorted(new["identifier"].unique()) if len(new) else []
    old_ids = sorted(old["identifier"].dropna().unique())

    new.to_csv(results_path, index=False)

    manifest = {
        "experiment": "EXP-024 independent extraction reproduction",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "method": "BeautifulSoup text extraction and independent regex",
        "html_pages_scanned": len(html_files),
        "candidate_occurrences": len(new),
        "distinct_identifiers": len(new_ids),
        "original_distinct_identifiers": old_ids,
        "reproduced_distinct_identifiers": new_ids,
        "identifier_sets_match": old_ids == new_ids,
        "missing_identifiers": sorted(set(old_ids) - set(new_ids)),
        "additional_identifiers": sorted(set(new_ids) - set(old_ids)),
        "input_html_sha256": input_hashes,
        "output_csv": _rel(results_path, project_dir),
        "output_csv_sha256": hashlib.sha256(
            results_path.read_bytes()
        ).hexdigest(),
        "limitations": LIMITATIONS,
    }

    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
    manifest["_manifest_path"] = str(manifest_path)
    return manifest


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="EXP-024 independent extraction reproduction (NOT the original EXP-024 code).")
    ap.add_argument("--project-dir", type=Path, default=None,
                    help="repository root (default: VATDISC_PROJECT_DIR, then the repository layout)")
    ap.add_argument("--out-dir", type=Path, default=None,
                    help=f"output folder (default: <project>/{OUT_REL}); existing outputs are never overwritten")
    args = ap.parse_args(argv)
    project_dir = args.project_dir or default_project_dir()

    manifest = run(project_dir, args.out_dir)
    manifest_path = Path(manifest.pop("_manifest_path"))

    print("HTML PAGES:", manifest["html_pages_scanned"])
    print("CANDIDATE OCCURRENCES:", manifest["candidate_occurrences"])
    print("IDENTIFIER SETS MATCH:", manifest["identifier_sets_match"])
    print("MISSING:", manifest["missing_identifiers"])
    print("ADDITIONAL:", manifest["additional_identifiers"])
    print("CSV SHA256:", manifest["output_csv_sha256"])
    print("MANIFEST:", manifest_path)
    print("MANIFEST SHA256:", hashlib.sha256(manifest_path.read_bytes()).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
