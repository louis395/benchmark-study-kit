"""Check one company's judge and scorer files, then mark the company done.

Usage:
  python3 scripts/verify.py acme
  python3 scripts/verify.py --all

For each company it checks that:
  - judge.json and scores.json are valid JSON in the expected shape
  - both use the current rubric version and exactly the rubric's dimension IDs
  - every score is 0, 1, 2, 3, or n/a
  - every quote is at least 3 words and appears on a saved page
  - every screenshot named exists
  - no score above 0 is left without evidence

Results go in data/<slug>/checks.json. A company is marked done (data/<slug>/done.json)
only when both files pass the structure checks. Failed quotes don't block it: they're
flagged for your review instead.
"""
import argparse
import json
import sys
from datetime import datetime, timezone

from common import (DATA, INVALID, as_score, company_dir, fail, load_sample, norm,
                    read_text, rubric_ids, rubric_sha, rubric_version)

RATERS = {"judge": "judge.json", "scorer": "scores.json"}


def load_rater(path, ids, version):
    errors = []
    if not path.exists():
        return None, [f"{path.name} is missing"]
    try:
        obj = json.loads(read_text(path))
    except json.JSONDecodeError as e:
        return None, [f"{path.name} isn't valid JSON: {e}"]
    if str(obj.get("rubric_version")) != str(version):
        errors.append(f"{path.name} uses rubric version {obj.get('rubric_version')}, current is {version}")
    dims = obj.get("dimensions")
    if not isinstance(dims, list):
        return None, errors + [f"{path.name} has no 'dimensions' list"]
    seen = [d.get("id") for d in dims if isinstance(d, dict)]
    missing = [i for i in ids if i not in seen]
    extra = [i for i in seen if i not in ids]
    dups = sorted({i for i in seen if seen.count(i) > 1})
    if missing:
        errors.append(f"{path.name} is missing dimension IDs: {', '.join(missing)}")
    if extra:
        errors.append(f"{path.name} has IDs that aren't in the rubric: {', '.join(map(str, extra))}")
    if dups:
        errors.append(f"{path.name} repeats IDs: {', '.join(dups)}")
    for d in dims:
        if not isinstance(d, dict):
            errors.append(f"{path.name} has a dimension that isn't an object")
            continue
        if as_score(d.get("score")) is INVALID:
            errors.append(f"{path.name} {d.get('id')}: score must be 0, 1, 2, 3, or \"n/a\", got {d.get('score')!r}")
        for key in ("quotes", "screenshots"):
            val = d.get(key, [])
            if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
                errors.append(f"{path.name} {d.get('id')}: '{key}' must be a list of text")
    return obj, errors


def check_evidence(slug_dir, dims, corpus):
    out = {}
    for d in dims:
        if not isinstance(d, dict):
            continue
        score = as_score(d.get("score"))
        quotes = []
        for q in d.get("quotes", []) if isinstance(d.get("quotes"), list) else []:
            if not isinstance(q, str):
                continue
            n = norm(q)
            too_short = len(n.split()) < 3
            quotes.append({"quote": q, "found": (not too_short) and n in corpus, "too_short": too_short})
        shots = []
        for name in d.get("screenshots", []) if isinstance(d.get("screenshots"), list) else []:
            if isinstance(name, str):
                shots.append({"file": name, "exists": (slug_dir / "screenshots" / name).exists()})
        has_evidence = any(q["found"] for q in quotes) or any(s["exists"] for s in shots)
        out[d.get("id")] = {
            "score": "n/a" if score is None else score,
            "unsure": bool(d.get("unsure")),
            "why": str(d.get("why", "")),
            "quotes": quotes,
            "screenshots": shots,
            "quote_failed": any(not q["found"] for q in quotes) or any(not s["exists"] for s in shots),
            "no_evidence": isinstance(score, int) and score > 0 and not has_evidence,
        }
    return out


def verify(slug, ids, version, sha):
    slug_dir = company_dir(slug)
    pages = sorted((slug_dir / "pages").glob("*.md")) if (slug_dir / "pages").exists() else []
    corpus = norm(" ".join(read_text(p) for p in pages))
    result = {"slug": slug, "rubric_version": version, "rubric_sha": sha,
              "checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
              "errors": [], "raters": {}}
    if not pages:
        result["errors"].append("no saved pages: run collect first")
    for rater, fname in RATERS.items():
        obj, errors = load_rater(slug_dir / fname, ids, version)
        result["errors"] += errors
        if obj and isinstance(obj.get("dimensions"), list):
            result["raters"][rater] = check_evidence(slug_dir, obj["dimensions"], corpus)

    (slug_dir / "checks.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    marker = slug_dir / "done.json"
    if result["errors"]:
        if marker.exists():
            marker.unlink()
        print(f"{slug}: NOT DONE")
        for e in result["errors"]:
            print(f"  - {e}")
        return False

    marker.write_text(json.dumps({"rubric_version": version, "rubric_sha": sha,
                                  "verified_at": result["checked_at"]}, indent=2), encoding="utf-8")
    parts = []
    for rater, dims in result["raters"].items():
        qs = [q for d in dims.values() for q in d["quotes"]]
        found = sum(q["found"] for q in qs)
        no_ev = sum(d["no_evidence"] for d in dims.values())
        parts.append(f"{rater} quotes found {found}/{len(qs)}, no evidence {no_ev}")
    print(f"{slug}: done ({'; '.join(parts)})")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slugs", nargs="*")
    ap.add_argument("--all", action="store_true", help="every company that has both files")
    args = ap.parse_args()
    version, sha, ids = rubric_version(), rubric_sha(), rubric_ids()
    if not ids:
        fail("no dimension IDs in study/rubric.md")
    if args.all:
        slugs = [r["slug"].strip() for r in load_sample()
                 if (DATA / r["slug"].strip() / "judge.json").exists()
                 and (DATA / r["slug"].strip() / "scores.json").exists()]
    else:
        slugs = [s.strip(" ,") for s in args.slugs if s.strip(" ,")]
    if not slugs:
        fail("name at least one slug, or use --all")
    ok = [verify(s, ids, version, sha) for s in slugs]
    sys.exit(0 if all(ok) else 1)


if __name__ == "__main__":
    main()
