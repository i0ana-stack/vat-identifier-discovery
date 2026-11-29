#!/usr/bin/env python3
"""Read-only reconstruction of Notebook 02's final result tables from a run checkpoint.

Why: EXP-022 (`run_20261123T215449Z`) processed and checkpointed all 400 companies, but
Notebook 02's results step (rev5, cell 18) never wrote its four CSVs. This script rebuilds
those tables from `checkpoint_companies.jsonl` using **the same logic as cell 18** and the
original vatdisc 0.1.3 functions. It does not re-classify anything. Each company's outcome
is the one stored in the checkpoint at run time. `classify_outcome` is re-applied only as a
cross-check, and its result is reported, never substituted.

Safety:
- The run folder is only read. Every file in it is hashed before and after, and the script
  stops if anything changed.
- The output folder must be outside the run folder and must not already contain files.
- Nothing is written to the run folder, the notebook or the library.

Usage (Colab or local):
    python scripts/reconstruct_exp022.py \
        --repo /content/drive/MyDrive/<repo> \
        --run-dir /content/drive/MyDrive/<repo>/data/results/full/run_20261123T215449Z \
        --out /content/drive/MyDrive/<repo>/data/derived/exp022_reconstruction
"""
from __future__ import annotations

import argparse
import dataclasses
import datetime as _dt
import hashlib
import json
import platform
import sys
from pathlib import Path

# Figures previously reported for EXP-022 (docs/04_experiment_log.md, EXP-022). They are
# compared, never imposed: a mismatch is reported as a discrepancy.
REPORTED_EXP022 = {
    "n_companies": 400,
    "outcome:NO_DOMAIN_RESOLVED": 171,
    "outcome:NO_ASSOCIATED_SITE_FOUND": 136,
    "outcome:BLOCKED_BY_ROBOTS": 54,
    "outcome:ASSOCIATED_SITE_NO_VAT_FOUND": 30,
    "outcome:VAT_CANDIDATE_ON_ASSOCIATED_SITE": 6,
    "outcome:VAT_CANDIDATE_ON_WEAK_SITE": 3,
    "company_level_errors": 0,
    "candidate_bearing_companies": 9,
    "distinct_vat_numbers": 9,
    "company_domain_vat_combinations": 10,
    "associated_site_companies_STRONG": 5,
    "associated_site_companies_MEDIUM": 1,
    "weak_site_companies_NONE": 3,
    "stratum:S1_no_accounts_yet": 2,
    "stratum:S2_micro": 1,
    "stratum:S3_small": 2,
    "stratum:S4_larger_or_subsidiary": 4,
    "weighted_yield_pct_3dp": 1.684,
    "weighted_ci_low_pct_2dp": 0.31,
    "weighted_ci_high_pct_2dp": 3.06,
}
OUTPUT_NAMES = ["company_outcomes.csv", "domain_attempts.csv", "vat_candidates.csv",
                "pipeline_errors.csv"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:                      # read-only
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot(folder: Path) -> dict:
    return {p.name: {"bytes": p.stat().st_size, "sha256": sha256_file(p)}
            for p in sorted(folder.iterdir()) if p.is_file()}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", required=True, help="repository root (contains src/ and data/)")
    ap.add_argument("--run-dir", required=True, help="original run folder (read only)")
    ap.add_argument("--out", required=True, help="new output folder, outside the run folder")
    ap.add_argument("--reported", choices=["exp022", "none"], default="exp022",
                    help="which previously reported figures to reconcile against")
    a = ap.parse_args(argv)

    repo, run_dir, out = (Path(a.repo).resolve(), Path(a.run_dir).resolve(),
                          Path(a.out).resolve())
    ckpt, man_path = run_dir / "checkpoint_companies.jsonl", run_dir / "run_manifest.json"
    for p in (ckpt, man_path):
        if not p.is_file():
            sys.exit(f"STOP: {p} not found")
    if out == run_dir or run_dir in out.parents:
        sys.exit("STOP: the output folder must be outside the run folder")
    if out.exists() and any(out.iterdir()):
        sys.exit(f"STOP: {out} already contains files; nothing is overwritten")

    sys.path.insert(0, str(repo / "src"))
    import pandas as pd
    import vatdisc
    from vatdisc import discover_web as dw
    from vatdisc import estimate as est

    before = snapshot(run_dir)
    manifest = json.loads(man_path.read_text(encoding="utf-8"))
    lib_version = vatdisc.__version__.split()[0]
    if lib_version != manifest.get("vatdisc_version"):
        sys.exit(f"STOP: library {lib_version} differs from the run's "
                 f"{manifest.get('vatdisc_version')}; use the same code version")

    # ---- targets, exactly as Notebook 02 defines them (sample order) ------------------
    smp = pd.read_csv(repo / "data" / "sample" / "uk_sample_v1.csv", dtype=str,
                      keep_default_na=False)
    fingerprint = hashlib.sha256(",".join(sorted(smp.company_number)).encode()).hexdigest()
    if fingerprint != manifest.get("sample_fingerprint"):
        sys.exit("STOP: sample fingerprint differs from the run manifest")
    target_ids = manifest.get("target_sample_ids") or list(smp.sample_id)
    targets = smp[smp.sample_id.isin(target_ids)].reset_index(drop=True)

    # ---- Notebook 02 rev5 cell 18 logic (unchanged except the output folder) -----------
    lines = ckpt.read_bytes().decode("utf-8").splitlines()
    recs, n_records = {}, 0
    for line in lines:
        if line.strip():
            d = json.loads(line); recs[d["sample_id"]] = d; n_records += 1   # last record wins
    missing = sorted(set(targets.sample_id) - set(recs))
    if missing:
        sys.exit(f"STOP: {len(missing)} target companies missing from the checkpoint, "
                 f"e.g. {missing[:5]}")
    not_targets = sorted(set(recs) - set(targets.sample_id))
    fields = {f.name for f in dataclasses.fields(dw.CompanyResult)}
    results = [dw.CompanyResult(**{k: v for k, v in recs[s].items() if k in fields})
               for s in targets.sample_id]
    outcomes = pd.DataFrame([{k: v for k, v in r.__dict__.items()
                              if k not in ("attempts", "candidates")}
                             for r in results]).sort_values("sample_id")
    attempts = dw.attempts_frame(results)
    cands = dw.candidates_frame(results)
    assert sorted(outcomes.sample_id) == sorted(targets.sample_id)
    errors = outcomes[outcomes.n_errors > 0][["sample_id", "company_name", "stratum", "outcome",
                                              "n_errors", "error_detail"]]
    out.mkdir(parents=True, exist_ok=True)
    outcomes.to_csv(out / "company_outcomes.csv", index=False)
    attempts.to_csv(out / "domain_attempts.csv", index=False)
    cands.to_csv(out / "vat_candidates.csv", index=False)
    errors.to_csv(out / "pipeline_errors.csv", index=False)

    # ---- the same summary counts cell 18 would have put in the manifest ------------------
    fetch_errs = attempts[attempts.resolves & (attempts.error != "")] if len(attempts) else attempts
    resolved = attempts[attempts.resolves] if len(attempts) else attempts
    summary = {
        "n_companies_in_results": int(len(outcomes)),
        "outcome_counts": {k: int(v) for k, v in outcomes.outcome.value_counts().items()},
        "n_companies_with_exceptions": int(len(errors)),
        "n_domain_attempts": int(len(attempts)),
        "n_domains_resolved": int(attempts.resolves.sum()) if len(attempts) else 0,
        "n_resolved_attempts_with_fetch_error": int(len(fetch_errs)),
        "n_companies_with_fetch_errors": int(fetch_errs.sample_id.nunique()) if len(fetch_errs) else 0,
        "n_vat_candidates": int(len(cands)),
        "total_company_seconds": float(outcomes.seconds.sum()),
        "robots_status_counts": ({k: int(v) for k, v in resolved.robots_status.replace("", "(not fetched)")
                                  .value_counts().items()} if len(attempts) else {}),
        "robots_basis_counts": ({k: int(v) for k, v in resolved.robots_basis.replace("", "(not fetched)")
                                 .value_counts().items()} if len(attempts) else {}),
        "n_pages_blocked_by_robots": int(attempts.pages_blocked_by_robots.sum()) if len(attempts) else 0,
        "n_companies_blocked_by_robots": int((outcomes.outcome == "BLOCKED_BY_ROBOTS").sum()),
    }

    # ---- cross-check only: re-apply the original classifier to the stored records -------
    reclass = [(r.sample_id, r.outcome, dw.classify_outcome(r)) for r in results]
    outcome_mismatches = [{"sample_id": s, "stored": a_, "reclassified": b_}
                          for s, a_, b_ in reclass if a_ != b_]

    # ---- derived reconciliation figures --------------------------------------------------
    rank = dw.EVIDENCE_RANK
    cand_outcomes = ("VAT_CANDIDATE_ON_ASSOCIATED_SITE", "VAT_CANDIDATE_ON_WEAK_SITE")
    bearing = outcomes[outcomes.outcome.isin(cand_outcomes)]
    cv = cands[cands.checksum_valid == True] if len(cands) else cands   # noqa: E712
    assoc_grade, weak_grade = {}, {}
    for r in results:
        valid = [c for c in r.candidates if c.get("checksum_valid")]
        if r.outcome == "VAT_CANDIDATE_ON_ASSOCIATED_SITE":
            best = max((c["domain_evidence"] for c in valid if rank[c["domain_evidence"]] >= 2),
                       key=lambda e: rank[e])
            assoc_grade[best] = assoc_grade.get(best, 0) + 1
        elif r.outcome == "VAT_CANDIDATE_ON_WEAK_SITE":
            best = max((c["domain_evidence"] for c in valid), key=lambda e: rank[e])
            weak_grade[best] = weak_grade.get(best, 0) + 1
    frame = pd.read_csv(repo / "data" / "sample" / "frame_counts.csv")
    N_h = dict(zip(frame.stratum, frame.N_h))
    est_df = outcomes[["stratum"]].copy()
    est_df["y"] = outcomes.outcome.isin(cand_outcomes).astype(int)
    est_df["N_h"] = est_df.stratum.map(N_h)
    w = est.stratified_proportion(est_df, "y", uncovered=int(N_h.get("OTHER", 0)))
    derived = {
        "n_companies": int(len(outcomes)),
        **{f"outcome:{k}": int((outcomes.outcome == k).sum())
           for k in sorted(set(outcomes.outcome) | {k.split(':', 1)[1] for k in REPORTED_EXP022
                                                    if k.startswith('outcome:')})},
        "company_level_errors": int(len(errors)),
        "candidate_bearing_companies": int(len(bearing)),
        "distinct_vat_numbers": int(cands.vrn.nunique()) if len(cands) else 0,
        "company_domain_vat_combinations": (int(cands[["sample_id", "domain", "vrn"]]
                                                .drop_duplicates().shape[0]) if len(cands) else 0),
        "associated_site_companies_STRONG": assoc_grade.get("STRONG", 0),
        "associated_site_companies_MEDIUM": assoc_grade.get("MEDIUM", 0),
        "weak_site_companies_NONE": weak_grade.get("NONE", 0),
        "weak_site_companies_WEAK": weak_grade.get("WEAK", 0),
        **{f"stratum:{h}": int(bearing.stratum.eq(h).sum())
           for h in sorted(N_h) if h != "OTHER"},
        "weighted_yield_pct_3dp": round(100 * w.p_st, 3),
        "weighted_ci_low_pct_2dp": round(100 * w.ci_low, 2),
        "weighted_ci_high_pct_2dp": round(100 * w.ci_high, 2),
        # informational: alternative definitions, never used to force a match
        "info:candidate_rows_all": int(len(cands)),
        "info:candidate_rows_checksum_valid": int(len(cv)),
        "info:companies_with_any_candidate_row": int(cands.sample_id.nunique()) if len(cands) else 0,
        "info:distinct_vat_numbers_checksum_valid": int(cv.vrn.nunique()) if len(cv) else 0,
        "info:combinations_checksum_valid": (int(cv[["sample_id", "domain", "vrn"]]
                                                 .drop_duplicates().shape[0]) if len(cv) else 0),
    }
    reported = REPORTED_EXP022 if a.reported == "exp022" else {}
    recon_rows = []
    for k in sorted(set(derived) | set(reported)):
        rep, got = reported.get(k), derived.get(k)
        status = ("INFO" if rep is None else ("MATCH" if rep == got else "DISCREPANCY"))
        recon_rows.append({"item": k, "reported": rep, "reconstructed": got, "status": status})
    recon = pd.DataFrame(recon_rows, dtype=object)   # keep integers as integers
    recon.to_csv(out / "reconciliation.csv", index=False)

    # ---- candidate completeness (no snippet text copied here) ----------------------------
    comp = []
    for _, c in cands.iterrows():
        def ok(col):
            v = c.get(col)
            return bool(v is not None and v == v and str(v).strip() != "")
        comp.append({"candidate_id": c["candidate_id"], "sample_id": c["sample_id"],
                     "vrn_present": ok("vrn"),
                     "vrn_digits": len(str(c["vrn"])) if ok("vrn") else 0,
                     "checksum_valid": bool(c.get("checksum_valid")),
                     "company_number_present": ok("company_number"),
                     "domain_present": ok("domain"),
                     "domain_evidence": c.get("domain_evidence"),
                     "url_present": ok("url"), "context_present": ok("context"),
                     "page_sha256_present": ok("page_sha256"), "fetched_at_present": ok("fetched_at"),
                     "complete_core": all(ok(x) for x in ("vrn", "company_number", "domain",
                                                         "domain_evidence", "context"))})
    comp_df = pd.DataFrame(comp, columns=["candidate_id", "sample_id", "vrn_present", "vrn_digits",
                                          "checksum_valid", "company_number_present", "domain_present",
                                          "domain_evidence", "url_present", "context_present",
                                          "page_sha256_present", "fetched_at_present", "complete_core"])
    comp_df.to_csv(out / "candidate_completeness.csv", index=False)

    # ---- the run folder must be byte-identical to before ---------------------------------
    after = snapshot(run_dir)
    if after != before:
        sys.exit("STOP: the run folder changed during reconstruction - investigate")

    here = Path(__file__).resolve()
    meta = {
        "what": "Read-only reconstruction of Notebook 02 final result tables from a checkpoint",
        "reconstructed_utc": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "method": ("Notebook 02 rev5 cell 18 logic applied to checkpoint_companies.jsonl "
                   "(last record per sample_id wins), using vatdisc functions CompanyResult, "
                   "attempts_frame, candidates_frame; outcomes are those stored at run time; "
                   "classify_outcome re-applied as a cross-check only"),
        "source": {"run_dir": str(run_dir), "run_id": manifest.get("run_id"),
                   "run_folder_files": before, "run_folder_unchanged": True,
                   "manifest_status": manifest.get("status"), "mode": manifest.get("mode"),
                   "vatdisc_version": manifest.get("vatdisc_version"),
                   "notebook_revision": manifest.get("notebook_revision"),
                   "config_MAX_WORKERS": (manifest.get("config") or {}).get("MAX_WORKERS"),
                   "sessions": manifest.get("sessions")},
        "checkpoint": {"path": str(ckpt), "bytes": before[ckpt.name]["bytes"],
                       "sha256": before[ckpt.name]["sha256"], "json_records": n_records,
                       "unique_sample_ids": len(recs),
                       "duplicate_records_superseded": n_records - len(recs),
                       "records_not_in_targets": not_targets},
        "code": {"script": str(here), "script_sha256": sha256_file(here),
                 "vatdisc_version": lib_version,
                 "discover_web_sha256": sha256_file(Path(dw.__file__)),
                 "estimate_sha256": sha256_file(Path(est.__file__)),
                 "python": platform.python_version(), "pandas": pd.__version__},
        "sample_fingerprint": fingerprint,
        "summary_counts_as_cell18": summary,
        "classify_outcome_cross_check": {"n_mismatches": len(outcome_mismatches),
                                         "mismatches": outcome_mismatches},
        "reconciliation_status_counts": recon.status.value_counts().to_dict(),
        "outputs": {n: {"bytes": (out / n).stat().st_size, "sha256": sha256_file(out / n)}
                    for n in OUTPUT_NAMES + ["reconciliation.csv", "candidate_completeness.csv"]},
    }
    (out / "reconstruction_manifest.json").write_text(json.dumps(meta, indent=2, default=str),
                                                      encoding="utf-8")
    (out / "README.md").write_text(
        "# DERIVED DATA: reconstructed, not original pipeline output\n\n"
        f"Reconstructed on {meta['reconstructed_utc']} from `{ckpt.name}` of run "
        f"`{manifest.get('run_id')}` (sha256 `{meta['checkpoint']['sha256']}`), read-only.\n"
        "The original run was not finalised: Notebook 02 never wrote these tables. They are "
        "rebuilt with the notebook's own results-step logic; see `reconstruction_manifest.json`.\n\n"
        "- Candidate VAT numbers here are **not HMRC-verified**.\n"
        "- Contains VAT candidates and redacted context snippets: **not for publication** "
        "before the D-010 privacy review.\n", encoding="utf-8")

    # ---- report ------------------------------------------------------------------------
    print(f"run {manifest.get('run_id')} | checkpoint {meta['checkpoint']['bytes']} bytes, "
          f"sha256 {meta['checkpoint']['sha256']}")
    print(f"records {n_records}, unique {len(recs)}, superseded duplicates "
          f"{n_records - len(recs)}, not in targets {len(not_targets)}")
    print(f"companies {len(outcomes)} | attempts {len(attempts)} | candidates {len(cands)} | "
          f"error rows {len(errors)} | classify_outcome mismatches {len(outcome_mismatches)}")
    with pd.option_context("display.width", 140, "display.max_rows", 100):
        print(recon.to_string(index=False))
        print(comp_df.to_string(index=False) if len(comp_df) else "(no candidate rows)")
    print("run folder unchanged:", after == before, "| outputs in", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
