"""Sampling frame, stratification and a reproducible stratified sample.

Design (see docs/05_sampling_design.md):
  * Target population: UK incorporated businesses that could appear as suppliers.
  * Frame: Active; Private Ltd / PLC / LLP; not dormant; has a postcode;
    primary SIC not 99999 (dormant) or 98000 (residents' property management).
  * Strata: accounts category as a size proxy (S1-S4).
  * Selection: within each stratum, order companies by md5(seed || company_number)
    and take the first n. This "hash sampling" gives the same sample on any
    machine, any thread count, any row order - unlike RANDOM() with a seed.
  * Weights: N_h / n_h, so weighted results describe the whole frame.
"""
from __future__ import annotations

import duckdb
import pandas as pd

from . import config

FRAME_WHERE = """
    company_status = 'Active'
    AND company_category IN ('Private Limited Company', 'Public Limited Company',
                             'Limited Liability Partnership')
    AND accounts_category <> 'DORMANT'
    AND sic_1 NOT LIKE '99999%'
    AND sic_1 NOT LIKE '98000%'
    AND postcode IS NOT NULL AND trim(postcode) <> ''
"""

STRATUM_CASE = """
    CASE
      WHEN accounts_category = 'NO ACCOUNTS FILED' THEN 'S1_no_accounts_yet'
      WHEN accounts_category = 'MICRO ENTITY' THEN 'S2_micro'
      WHEN accounts_category IN ('SMALL', 'TOTAL EXEMPTION FULL', 'TOTAL EXEMPTION SMALL',
                                 'UNAUDITED ABRIDGED', 'PARTIAL EXEMPTION') THEN 'S3_small'
      WHEN accounts_category IN ('FULL', 'GROUP', 'MEDIUM', 'AUDITED ABRIDGED',
                                 'AUDIT EXEMPTION SUBSIDIARY', 'FILING EXEMPTION SUBSIDIARY')
           THEN 'S4_larger_or_subsidiary'
      ELSE 'OTHER'
    END
"""

# SIC 2007 division (first two digits) -> section letter, for representativeness checks.
_SECTIONS = [("A", 1, 3), ("B", 5, 9), ("C", 10, 33), ("D", 35, 35), ("E", 36, 39),
             ("F", 41, 43), ("G", 45, 47), ("H", 49, 53), ("I", 55, 56), ("J", 58, 63),
             ("K", 64, 66), ("L", 68, 68), ("M", 69, 75), ("N", 77, 82), ("O", 84, 84),
             ("P", 85, 85), ("Q", 86, 88), ("R", 90, 93), ("S", 94, 96), ("T", 97, 98),
             ("U", 99, 99)]
SIC_SECTION_CASE = "CASE " + " ".join(
    f"WHEN try_cast(substr(sic_1,1,2) AS INT) BETWEEN {lo} AND {hi} THEN '{s}'"
    for s, lo, hi in _SECTIONS) + " ELSE 'none_supplied' END"

DERIVED = f"""
    {STRATUM_CASE} AS stratum,
    {SIC_SECTION_CASE} AS sic_section,
    CASE WHEN company_number LIKE 'SC%' OR company_number LIKE 'SO%' THEN 'Scotland'
         WHEN company_number LIKE 'NI%' OR company_number LIKE 'NC%' THEN 'Northern Ireland'
         ELSE 'England & Wales' END AS jurisdiction,
    CASE WHEN try_strptime(incorporation_date, '%d/%m/%Y') >= DATE '2024-11-01' THEN 'a_<2y'
         WHEN try_strptime(incorporation_date, '%d/%m/%Y') >= DATE '2016-11-01' THEN 'b_2-10y'
         ELSE 'c_10y+' END AS age_band
"""


def frame_view(con: duckdb.DuckDBPyConnection, parquet_path: str) -> None:
    """Create a view `frame` = the sampling frame with derived columns."""
    con.execute(f"""
        CREATE OR REPLACE VIEW frame AS
        SELECT *, {DERIVED}
        FROM read_parquet('{parquet_path}')
        WHERE {FRAME_WHERE}
    """)


def frame_counts(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    return con.execute(
        "SELECT stratum, count(*) AS N_h FROM frame GROUP BY 1 ORDER BY 1").df()


def draw_sample(con: duckdb.DuckDBPyConnection, n_per_stratum: int = config.N_PER_STRATUM,
                seed: str = config.SAMPLE_SEED) -> pd.DataFrame:
    """Hash-based stratified sample; drops the tiny 'OTHER' stratum (documented)."""
    df = con.execute(f"""
        WITH ranked AS (
          SELECT *,
                 md5('{seed}' || company_number) AS sample_key,
                 row_number() OVER (PARTITION BY stratum
                                    ORDER BY md5('{seed}' || company_number)) AS rk,
                 count(*) OVER (PARTITION BY stratum) AS N_h
          FROM frame WHERE stratum <> 'OTHER'
        )
        SELECT * EXCLUDE (rk) FROM ranked WHERE rk <= {int(n_per_stratum)}
        ORDER BY stratum, sample_key
    """).df()
    n_h = df.groupby("stratum")["company_number"].transform("count")
    df["n_h"] = n_h
    df["design_weight"] = df["N_h"] / df["n_h"]
    df.insert(0, "sample_id", [f"UK{i:04d}" for i in range(1, len(df) + 1)])
    return df


def representativeness(con: duckdb.DuckDBPyConnection, sample: pd.DataFrame,
                       var: str) -> pd.DataFrame:
    """Compare the distribution of `var` in frame vs weighted and unweighted sample."""
    frame = con.execute(
        f"SELECT {var}, count(*)::DOUBLE / sum(count(*)) OVER () AS frame_share "
        f"FROM frame WHERE stratum <> 'OTHER' GROUP BY 1").df()
    unw = sample[var].value_counts(normalize=True).rename("sample_share_unweighted")
    w = (sample.groupby(var)["design_weight"].sum() / sample["design_weight"].sum()
         ).rename("sample_share_weighted")
    out = frame.set_index(var).join(unw).join(w).fillna(0).sort_values(
        "frame_share", ascending=False)
    return out.round(4)


AUDIT_SIZES = {"S1_no_accounts_yet": 7, "S2_micro": 7, "S3_small": 8, "S4_larger_or_subsidiary": 8}
PILOT_PER_STRATUM = 5


def pilot_and_audit_subsets(smp: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Deterministic sub-samples, taken in sample_key order within each stratum.

    pilot (20) = first 5 per stratum; manual audit (30) = first 7/7/8/8, a SUPERSET of
    the pilot, so the 20 pilot companies are seen both by the pipeline and by a human.
    Taking the first k in hash order is itself a simple random sample within the stratum.
    """
    s = smp.sort_values(["stratum", "sample_key"])
    rank = s.groupby("stratum").cumcount()
    pilot = s[rank < PILOT_PER_STRATUM]
    audit = s[rank < s["stratum"].map(AUDIT_SIZES)]
    return pilot.reset_index(drop=True), audit.reset_index(drop=True)
