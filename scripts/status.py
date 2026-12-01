"""Show where every company is, list the ones that need work, or list one company's evidence.

Usage:
  python3 scripts/status.py                       # a table of every company
  python3 scripts/status.py --pending --limit 8   # slugs that need scoring (new or stale)
  python3 scripts/status.py --evidence acme       # evidence files for one company
"""
import argparse

from common import (company_dir, done_state, evidence_files, fail, load_sample,
                    rubric_sha, rubric_version)


def row(slug, version, sha):
    d = company_dir(slug)
    return {
        "slug": slug,
        "collected": (d / "pages" / "index.json").exists(),
        "judge": (d / "judge.json").exists(),
        "scorer": (d / "scores.json").exists(),
        "state": done_state(slug, version, sha),
        "error": (d / "error.txt").exists(),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pending", action="store_true", help="print slugs that need scoring")
    ap.add_argument("--limit", type=int, default=0, help="with --pending, at most this many")
    ap.add_argument("--evidence", metavar="SLUG", help="print one company's evidence files")
    args = ap.parse_args()

    if args.evidence:
        files = evidence_files(args.evidence)
        if not files:
            fail(f"no evidence for '{args.evidence}'. Run collect first.")
        print("\n".join(files))
        return

    version, sha = rubric_version(), rubric_sha()
    rows = [row(r["slug"].strip(), version, sha) for r in load_sample()]

    if args.pending:
        todo = [r["slug"] for r in rows if r["state"] != "done"]
        if args.limit:
            todo = todo[:args.limit]
        print(" ".join(todo))
        return

    yes = lambda b: "yes" if b else "-"
    print(f"Rubric version {version} ({sha})\n")
    print(f"{'slug':<24}{'collected':<11}{'judge':<7}{'scorer':<8}{'state':<9}error")
    for r in rows:
        print(f"{r['slug']:<24}{yes(r['collected']):<11}{yes(r['judge']):<7}"
              f"{yes(r['scorer']):<8}{r['state']:<9}{yes(r['error'])}")
    counts = {s: sum(1 for r in rows if r["state"] == s) for s in ("done", "stale", "pending")}
    print(f"\n{counts['done']} done, {counts['stale']} stale (rubric changed since), "
          f"{counts['pending']} pending, of {len(rows)}")


if __name__ == "__main__":
    main()
