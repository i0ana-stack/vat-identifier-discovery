"""Load the Companies House Basic Company Data CSVs into one validated Parquet file.

Why DuckDB: it streams the 2.8 GB of CSV from disk instead of loading it all
into RAM (as pandas would), and it runs inside Colab with no server.
"""
from __future__ import annotations

import csv
import hashlib
import json
import logging
from dataclasses import asdict, dataclass, field
from pathlib import Path

import duckdb

from . import config

log = logging.getLogger(__name__)


@dataclass
class IngestReport:
    """All recorded checks, written next to the Parquet file as provenance."""
    snapshot_date: str
    files: dict = field(default_factory=dict)          # name -> {sha256, rows}
    header_identical: bool = False
    n_columns: int = 0
    total_rows: int = 0
    distinct_company_numbers: int = 0
    null_or_bad_company_numbers: int = 0
    rows_with_dissolution_date: int = 0
    multiline_company_names: list = field(default_factory=list)
    checks_passed: bool = False


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def _header(path: Path) -> list[str]:
    with open(path, newline="", encoding="utf-8") as fh:
        return [c.strip() for c in next(csv.reader(fh))]


def build_parquet(raw_dir: str | Path, out_path: str | Path,
                  zip_dir: str | Path | None = None) -> IngestReport:
    """Validate the 7 CSV parts and write one Parquet file with KEEP_COLUMNS.

    raw_dir : folder containing the extracted CSVs.
    zip_dir : optional folder with the original ZIPs, hashed for lineage.
    """
    raw_dir, out_path = Path(raw_dir), Path(out_path)
    rep = IngestReport(snapshot_date=config.SNAPSHOT_DATE)

    paths = [raw_dir / config.RAW_PATTERN.format(n=n) for n in range(1, config.N_PARTS + 1)]
    missing = [p.name for p in paths if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing CSV parts: {missing}")

    # 1. Headers must be identical across parts (otherwise UNION would misalign columns).
    headers = [_header(p) for p in paths]
    rep.header_identical = all(h == headers[0] for h in headers)
    rep.n_columns = len(headers[0])
    if not rep.header_identical:
        raise ValueError("CSV headers differ between parts")

    missing_cols = set(config.KEEP_COLUMNS) - set(headers[0])
    if missing_cols:
        raise ValueError(f"Expected columns not found: {missing_cols}")

    # 2. Lineage: hash the original ZIPs if available.
    if zip_dir:
        for z in sorted(Path(zip_dir).glob("BasicCompanyData-*.zip")):
            rep.files.setdefault(z.stem, {})["zip_sha256"] = sha256_file(z)
            log.info("hashed %s", z.name)

    con = duckdb.connect()
    select = ", ".join(f'"{src}" AS {dst}' for src, dst in config.KEEP_COLUMNS.items())
    glob = str(raw_dir / "BasicCompanyData-*-part*_7.csv")
    con.execute(f"""
        CREATE TABLE ch AS
        SELECT {select},
               regexp_extract(filename, 'part(\\d)_7', 1) AS source_part
        FROM read_csv('{glob}', all_varchar=true, header=true, filename=true)
    """)

    for part, n in con.execute(
            "SELECT source_part, count(*) FROM ch GROUP BY 1 ORDER BY 1").fetchall():
        rep.files.setdefault(f"BasicCompanyData-{config.SNAPSHOT_DATE}-part{part}_7", {})["rows"] = n

    rep.total_rows, rep.distinct_company_numbers = con.execute(
        "SELECT count(*), count(DISTINCT company_number) FROM ch").fetchone()
    rep.null_or_bad_company_numbers = con.execute(
        "SELECT count(*) FROM ch WHERE company_number IS NULL "
        "OR NOT regexp_full_match(company_number, '[A-Z0-9]{8}')").fetchone()[0]
    rep.rows_with_dissolution_date = con.execute(f"""
        SELECT count(*) FROM read_csv('{glob}', all_varchar=true, header=true)
        WHERE "DissolutionDate" IS NOT NULL AND "DissolutionDate" <> ''""").fetchone()[0]
    rep.multiline_company_names = [r[0] for r in con.execute(
        "SELECT company_number FROM ch WHERE strpos(company_name, chr(10)) > 0").fetchall()]

    rep.checks_passed = (
        rep.header_identical
        and rep.total_rows == rep.distinct_company_numbers
        and rep.null_or_bad_company_numbers == 0
    )
    if not rep.checks_passed:
        log.warning("Validation checks FAILED: %s", rep)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    con.execute(f"COPY ch TO '{out_path}' (FORMAT parquet, COMPRESSION zstd)")
    Path(str(out_path) + ".report.json").write_text(json.dumps(asdict(rep), indent=2))
    log.info("wrote %s (%d rows)", out_path, rep.total_rows)
    return rep
