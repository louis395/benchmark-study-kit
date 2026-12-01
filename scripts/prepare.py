"""Get companies ready for scoring: move any old score files out of the way.

Usage: python3 scripts/prepare.py acme globex

The judge runs first and must never see an earlier score. So before a company is
scored (or rescored after a rubric change), this moves judge.json, scores.json,
checks.json, done.json, and the optional reviewer files into
data/<slug>/archive/<timestamp>/. Nothing is deleted.

It then prints each company's evidence files, which is the exact list to hand to
the judge and the scorer.
"""
import argparse
import shutil
from datetime import datetime, timezone

from common import company_dir, evidence_files, fail

OLD_FILES = ("judge.json", "scores.json", "checks.json", "done.json",
             "devils-advocate.json", "gaps.json", "error.txt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slugs", nargs="+")
    args = ap.parse_args()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for slug in [s.strip(" ,") for s in args.slugs if s.strip(" ,")]:
        d = company_dir(slug)
        files = evidence_files(slug)
        if not files:
            fail(f"{slug}: no evidence yet. Run python3 scripts/collect.py {slug} first.")
        moved = [f for f in OLD_FILES if (d / f).exists()]
        if moved:
            dest = d / "archive" / stamp
            dest.mkdir(parents=True, exist_ok=True)
            for f in moved:
                shutil.move(str(d / f), str(dest / f))
        print(f"{slug}: ready" + (f" (archived {', '.join(moved)})" if moved else ""))
        for f in files:
            print(f"  {f}")


if __name__ == "__main__":
    main()
