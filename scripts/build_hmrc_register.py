#!/usr/bin/env python3
"""Build the EXP-022 manual HMRC verification register (one row per distinct VAT number).

Two modes, both read-only on their inputs:

  build  -> data/verification/exp022_hmrc_manual_checks.csv  (+ checklist .md, provenance .json)
            Everything that existing evidence establishes is filled in: target company, Companies
            House name, number, town and postcode, domains, evidence grade, source URLs and context.
            Only the fields that need the GOV.UK checker are left blank.

  score  -> data/verification/exp022_hmrc_manual_checks_scored.csv (a new file)
            Run after the manual checks have been typed into the register. It compares the HMRC
            name and postcode with Companies House and proposes a match class under the DRAFT rules
            in docs/12 §2 V3. These are proposals only until Veronica decides D-027.
            `final_match_class` stays for the reviewer.

No HMRC request of any kind is made here (D-003: verification is manual only).
Data minimisation (D-015): only the HMRC registered name, town and postcode are recorded,
never the full address.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import sys
from pathlib import Path

CHECKER_URL = "https://www.tax.service.gov.uk/check-vat-number/enter-vat-details"
START_URL = "https://www.gov.uk/check-uk-vat-number"
HMRC_FIELDS = ["checked_at_utc", "checker", "hmrc_result", "hmrc_registered_name",
               "hmrc_town", "hmrc_postcode", "evidence_note"]
LATER_FIELDS = ["name_check", "postcode_check", "proposed_match_class", "final_match_class",
                "match_reason", "notes"]
EVIDENCE_ORDER = {"STRONG": 0, "MEDIUM": 1, "WEAK": 2, "NONE": 3}


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _uniq(values) -> list[str]:
    out = []
    for v in values:
        v = str(v).strip()
        if v and v.lower() != "nan" and v not in out:
            out.append(v)
    return out


def build(repo: Path, derived: Path, outdir: Path) -> int:
    import pandas as pd
    cands_p, outc_p = derived / "vat_candidates.csv", derived / "company_outcomes.csv"
    for p in (cands_p, outc_p, derived / "reconstruction_manifest.json"):
        if not p.is_file():
            sys.exit(f"STOP: {p} not found")
    reg_p = outdir / "exp022_hmrc_manual_checks.csv"
    if reg_p.exists():
        sys.exit(f"STOP: {reg_p} already exists; it is never overwritten")

    recon = json.loads((derived / "reconstruction_manifest.json").read_text(encoding="utf-8"))
    expected = (recon.get("outputs") or {}).get("vat_candidates.csv", {}).get("sha256")
    actual = sha256_file(cands_p)
    if expected and expected != actual:
        sys.exit("STOP: vat_candidates.csv differs from the file recorded in reconstruction_manifest.json")

    cands = pd.read_csv(cands_p, dtype=str, keep_default_na=False)
    outc = pd.read_csv(outc_p, dtype=str, keep_default_na=False)
    smp = pd.read_csv(repo / "data" / "sample" / "uk_sample_v1.csv", dtype=str,
                      keep_default_na=False).set_index("sample_id")
    prev_cols = [c for c in smp.columns if c.startswith("previous_name_")]
    outcome_of = dict(zip(outc.sample_id, outc.outcome))

    rows = []
    for vrn, g in cands.groupby("vrn", sort=False):
        g = g.assign(_rank=g.domain_evidence.map(EVIDENCE_ORDER).fillna(9))
        g = g.sort_values(["_rank", "candidate_id"])
        best = g.iloc[0]
        sids = _uniq(g.sample_id)
        ch = [smp.loc[s] for s in sids if s in smp.index]
        flags = []
        if len(sids) > 1:
            flags.append("MULTI_COMPANY: the same number was found for more than one target company")
        if not (g.checksum_valid.str.lower() == "true").any():
            flags.append("CHECKSUM_INVALID: no row passes the VAT checksum")
        if best.domain_evidence == "NONE":
            flags.append("NO_ASSOCIATION: found only on sites with NONE association evidence; "
                         "a VALID result alone would not show it belongs to the target company")
        elif best.domain_evidence == "WEAK":
            flags.append("WEAK_ASSOCIATION: found only on sites with WEAK association evidence")
        rows.append({
            "check_no": 0,
            "vrn": vrn,
            "branch": "|".join(_uniq(g.branch)),
            "checksum_valid": "|".join(_uniq(g.checksum_valid)),
            "sample_id": "|".join(sids),
            "company_number": "|".join(_uniq(g.company_number)),
            "ch_company_name": "|".join(c["company_name"] for c in ch),
            "ch_previous_names": "|".join(_uniq(v for c in ch for v in c[prev_cols])),
            "ch_post_town": "|".join(c["post_town"] for c in ch),
            "ch_postcode": "|".join(c["postcode"] for c in ch),
            "stratum": "|".join(c["stratum"] for c in ch),
            "company_outcome": "|".join(outcome_of.get(s, "") for s in sids),
            "best_evidence": best.domain_evidence,
            "verification_tier": best.verification_tier,
            "domains": "|".join(_uniq(g.domain)),
            "source_urls": "|".join(_uniq(g.url)),
            "n_candidate_rows": len(g),
            "candidate_ids": "|".join(_uniq(g.candidate_id)),
            "example_raw": best.raw,
            "example_context": str(best.context)[:300],
            "flags": " ; ".join(flags),
            **{f: "" for f in HMRC_FIELDS + LATER_FIELDS},
        })
    reg = pd.DataFrame(rows)
    reg["_r"] = reg.best_evidence.map(EVIDENCE_ORDER).fillna(9)
    reg = reg.sort_values(["_r", "sample_id", "vrn"]).drop(columns="_r").reset_index(drop=True)
    reg["check_no"] = range(1, len(reg) + 1)

    outdir.mkdir(parents=True, exist_ok=True)
    reg.to_csv(reg_p, index=False)

    # checklist
    lines = ["# EXP-022: manual HMRC checks (GOV.UK \"Check a UK VAT number\")", "",
             f"Checker: {CHECKER_URL}  (start page: {START_URL})", "",
             "**For each number below:**",
             "1. Open the checker.",
             "2. Paste the VAT number.",
             "3. Do **not** tick the \"proof of check\" option. It needs your own VAT number.",
             "4. In `exp022_hmrc_manual_checks.csv`, fill in:",
             "   - `checked_at_utc`: date and time;",
             "   - `checker`: your initials;",
             "   - `hmrc_result`: `VALID` / `INVALID` / `ERROR`;",
             "   - `hmrc_registered_name`, `hmrc_town` and `hmrc_postcode`, copied exactly.",
             "",
             "Record **only** the name, town and postcode, never the full address (D-015). "
             "Use the checker manually only; never use a script (D-003). If the page fails, use "
             "`ERROR`, never `INVALID`.", ""]
    for _, r in reg.iterrows():
        lines.append(f"{r.check_no}. **{r.vrn}** — target {r.sample_id} · {r.ch_company_name} "
                     f"({r.company_number}, {r.ch_postcode}) · evidence {r.best_evidence} · "
                     f"site {r.domains.split('|')[0]}" + (f"  \n   ⚠ {r.flags}" if r.flags else ""))
    lines += ["", "Then send the filled CSV, or run "
              "`python scripts/build_hmrc_register.py score ...` to compute the comparisons."]
    (outdir / "exp022_hmrc_checklist.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    prov = {"built_utc": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "source_vat_candidates": {"path": str(cands_p), "sha256": actual,
                                      "matches_reconstruction_manifest": bool(expected)},
            "reconstruction_run": (recon.get("source") or {}).get("run_id"),
            "candidate_rows": int(len(cands)), "distinct_vat_numbers": int(len(reg)),
            "companies_linked": int(cands.sample_id.nunique()),
            "script_sha256": sha256_file(Path(__file__).resolve()),
            "register": str(reg_p), "register_sha256": sha256_file(reg_p)}
    (outdir / "exp022_hmrc_register_provenance.json").write_text(json.dumps(prov, indent=2),
                                                                encoding="utf-8")
    print(f"candidate rows {len(cands)} -> distinct VAT numbers {len(reg)} "
          f"(reported: 9{'' if len(reg) == 9 else ' -> DISCREPANCY'}) | companies "
          f"{cands.sample_id.nunique()} | combinations "
          f"{cands[['sample_id', 'domain', 'vrn']].drop_duplicates().shape[0]}")
    cols = ["check_no", "vrn", "sample_id", "company_number", "ch_company_name", "ch_postcode",
            "best_evidence", "domains", "n_candidate_rows", "flags"]
    import pandas as _pd
    with _pd.option_context("display.width", 200, "display.max_colwidth", 60):
        print(reg[cols].to_string(index=False))
    print("written:", reg_p, "|", outdir / "exp022_hmrc_checklist.md")
    return 0


def score(repo: Path, outdir: Path) -> int:
    import pandas as pd
    sys.path.insert(0, str(repo / "src"))
    from vatdisc.normalise import normalise_name, normalise_postcode, postcode_outward
    reg_p = outdir / "exp022_hmrc_manual_checks.csv"
    out_p = outdir / "exp022_hmrc_manual_checks_scored.csv"
    if out_p.exists():
        sys.exit(f"STOP: {out_p} already exists; it is never overwritten")
    reg = pd.read_csv(reg_p, dtype=str, keep_default_na=False)
    for i, r in reg.iterrows():
        res = r.hmrc_result.strip().upper()
        names = [normalise_name(n) for n in (r.ch_company_name.split("|")
                                             + r.ch_previous_names.split("|")) if n.strip()]
        hn = normalise_name(r.hmrc_registered_name)
        name_check = ("MISSING" if not hn else "MATCH" if hn in names else "DIFFERENT")
        hp, cps = normalise_postcode(r.hmrc_postcode), [normalise_postcode(p) for p in r.ch_postcode.split("|")]
        pc_check = ("MISSING" if not hp else "MATCH" if hp in cps else
                    "SAME_DISTRICT" if postcode_outward(r.hmrc_postcode) in
                    [postcode_outward(p) for p in r.ch_postcode.split("|")] else "DIFFERENT")
        if res not in ("VALID", "INVALID"):
            cls = "UNCHECKED"
        elif res == "INVALID":
            cls = "INVALID"
        elif name_check == "MATCH" and pc_check == "MATCH":
            cls = "MATCH"
        elif name_check == "DIFFERENT" and pc_check == "DIFFERENT":
            cls = "MISMATCH"          # reviewer may re-class as VAT_GROUP with written evidence
        else:
            cls = "AMBIGUOUS"         # partial agreement: investigate, never counted as correct
        reg.loc[i, ["name_check", "postcode_check", "proposed_match_class"]] = [name_check, pc_check, cls]
    reg.to_csv(out_p, index=False)
    print("PROPOSED classes (draft rules, docs/12 §2 V3; final only after D-027 and review):")
    print(reg.proposed_match_class.value_counts().to_string())
    print(reg[["check_no", "vrn", "sample_id", "hmrc_result", "name_check", "postcode_check",
               "proposed_match_class"]].to_string(index=False))
    print("written:", out_p)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mode", choices=["build", "score"])
    ap.add_argument("--repo", required=True)
    ap.add_argument("--derived", help="default: <repo>/data/derived/exp022_reconstruction")
    ap.add_argument("--out", help="default: <repo>/data/verification")
    a = ap.parse_args(argv)
    repo = Path(a.repo).resolve()
    derived = Path(a.derived).resolve() if a.derived else repo / "data/derived/exp022_reconstruction"
    outdir = Path(a.out).resolve() if a.out else repo / "data/verification"
    return build(repo, derived, outdir) if a.mode == "build" else score(repo, outdir)


if __name__ == "__main__":
    raise SystemExit(main())
