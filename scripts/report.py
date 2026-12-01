"""Turn the final scores into results and a summary.

Usage:
  python3 scripts/report.py            # every company must be done
  python3 scripts/report.py --partial  # report on the companies that are done so far

Writes:
  data/results.csv  one row per company and dimension, with the final score and where it came from
  data/summary.md   the figures, with group sizes, agreement, and your predictions to check

Final score for each company and dimension:
  - if the row is in data/review.csv, your final_score (it stops if any are blank)
  - otherwise the score both raters agreed on
"""
import argparse
import json
import re
import statistics
from datetime import datetime, timezone

from common import (DATA, INVALID, STUDY, as_score, fail, load_config, load_sample,
                    read_csv, read_text, rubric_dimensions, rubric_sha, rubric_version,
                    score_label, write_csv)
from review import agreement, kappa_words, load_pairs, ready_slugs


def final_scores(slugs):
    pairs = load_pairs(slugs)
    path = DATA / "review.csv"
    if not path.exists():
        fail("data/review.csv doesn't exist. Run python3 scripts/review.py first.")
    review = {(r["slug"], r["dimension"]): r for r in read_csv(path)}

    blank, invalid, changed, stale = [], [], [], []
    results = []
    for (slug, dim), (judge, scorer) in pairs.items():
        r = review.get((slug, dim))
        if r:
            if r.get("changed_since_decision") == "yes":
                changed.append(f"{slug} {dim}")
            raw = r.get("final_score", "").strip()
            if not raw:
                blank.append(f"{slug} {dim}")
                continue
            score = as_score(raw)
            if score is INVALID:
                invalid.append(f"{slug} {dim} ({raw})")
                continue
            results.append({"slug": slug, "dimension": dim, "score": score,
                            "source": "review", "decided_by": r.get("decided_by", "")})
        elif judge["score"] == scorer["score"]:
            score = None if judge["score"] == "n/a" else judge["score"]
            results.append({"slug": slug, "dimension": dim, "score": score,
                            "source": "agreed", "decided_by": "both raters"})
        else:
            stale.append(f"{slug} {dim}")

    msgs = []
    if blank:
        msgs.append("These rows in data/review.csv have no final_score yet:\n  " + "\n  ".join(blank))
    if invalid:
        msgs.append("These final_score values aren't 0, 1, 2, 3, or n/a:\n  " + "\n  ".join(invalid))
    if changed:
        msgs.append("These rows changed since you decided. Check them, then clear changed_since_decision:\n  "
                    + "\n  ".join(changed))
    if stale:
        msgs.append("The raters disagree on these but they aren't in data/review.csv. "
                    "Run python3 scripts/review.py again:\n  " + "\n  ".join(stale))
    if msgs:
        fail("\n\n".join(msgs))
    return results


def company_totals(results, ids):
    by = {}
    for r in results:
        by.setdefault(r["slug"], {})[r["dimension"]] = r["score"]
    totals = {}
    for slug, dims in by.items():
        scored = [v for v in dims.values() if v is not None]
        totals[slug] = {
            "scores": dims,
            "points": sum(scored),
            "possible": 3 * len(scored),
            "pct": (sum(scored) / (3 * len(scored))) if scored else None,
            "na": sum(1 for i in ids if dims.get(i) is None),
        }
    return totals


def passes(dims, rules, ids):
    for rule in rules:
        pool = ids if rule.get("dimensions", "all") == "all" else rule["dimensions"]
        hits = sum(1 for i in pool if isinstance(dims.get(i), int) and dims[i] >= rule["score_at_least"])
        if hits < rule["min_count"]:
            return False
    return True


def capture_range(slugs):
    dates = []
    for slug in slugs:
        index = DATA / slug / "pages" / "index.json"
        if index.exists():
            for e in json.loads(read_text(index)):
                if e.get("source") == "live" and e.get("file"):
                    dates.append(e["captured"][:10])
    return (min(dates), max(dates)) if dates else (None, None)


def predictions_list():
    text = read_text(STUDY / "predictions.md")
    m = re.search(r"(?ms)^##\s+Predictions\s*$(.*?)(?=^##\s|\Z)", text)
    items = re.findall(r"(?m)^[ \t]*\d+\.[ \t]*(.+)$", m.group(1)) if m else []
    return [i.strip() for i in items if i.strip() and not i.lower().startswith("example")]


def pct(x):
    return "n/a" if x is None else f"{x * 100:.0f}%"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--partial", action="store_true", help="report on the companies done so far")
    args = ap.parse_args()

    config = load_config()
    dims = rubric_dimensions()
    ids = [d["id"] for d in dims]
    names = {d["id"]: d["name"] for d in dims}
    ready, not_ready = ready_slugs()
    if not_ready and not args.partial:
        fail(f"Not done yet, or scored on an older rubric ({len(not_ready)}): "
             f"{', '.join(not_ready[:20])}{' ...' if len(not_ready) > 20 else ''}\n"
             "Finish them, or run with --partial and say so when you publish.")
    if not ready:
        fail("no companies are done yet.")

    results = final_scores(ready)
    write_csv(DATA / "results.csv",
              [{**r, "score": score_label(r["score"])} for r in sorted(results, key=lambda r: (r["slug"], r["dimension"]))],
              ["slug", "dimension", "score", "source", "decided_by"])

    totals = company_totals(results, ids)
    rules = config.get("threshold", [])
    min_group = config.get("min_group_size", 15)
    sample = {r["slug"].strip(): r for r in load_sample()}
    stats = agreement(load_pairs(ready))
    first, last = capture_range(ready)

    out = [f"# Study summary", "",
           f"Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d')} by scripts/report.py. "
           "Figures only: the findings and the story are yours to write.", "",
           f"- **Companies:** {len(ready)}" + (f" (partial: {len(not_ready)} not included)" if not_ready else ""),
           f"- **Rubric:** version {rubric_version()} ({rubric_sha()})",
           f"- **Pages captured:** {first} to {last}",
           f"- **Scores decided by you in review:** {sum(1 for r in results if r['source'] == 'review')} "
           f"of {len(results)}", ""]

    out += ["## By dimension", "",
            "| Dimension | Companies scored | n/a | Mean (0 to 3) | 0 | 1 | 2 | 3 |",
            "|---|---|---|---|---|---|---|---|"]
    for i in ids:
        vals = [r["score"] for r in results if r["dimension"] == i]
        scored = [v for v in vals if v is not None]
        mean = f"{statistics.mean(scored):.2f}" if scored else "n/a"
        dist = [sum(1 for v in scored if v == k) for k in range(4)]
        out.append(f"| {names[i]} | {len(scored)} | {len(vals) - len(scored)} | {mean} | "
                   + " | ".join(map(str, dist)) + " |")

    pcts = [t["pct"] for t in totals.values() if t["pct"] is not None]
    out += ["", "## Company totals", "",
            "Each company's points as a share of the points it could have scored "
            "(dimensions marked n/a are left out of both).", ""]
    if pcts:
        q = statistics.quantiles(pcts, n=4) if len(pcts) >= 4 else None
        out.append(f"- **Mean:** {pct(statistics.mean(pcts))}")
        out.append(f"- **Median:** {pct(statistics.median(pcts))}")
        if q:
            out.append(f"- **Middle half:** {pct(q[0])} to {pct(q[2])}")
        out.append(f"- **Lowest and highest:** {pct(min(pcts))} and {pct(max(pcts))}")
        with_na = sum(1 for t in totals.values() if t["na"])
        if with_na:
            out.append(f"- **Companies with at least one n/a:** {with_na}")

    if rules:
        passed = [s for s, t in totals.items() if passes(t["scores"], rules, ids)]
        out += ["", "## Threshold", "",
                f"**{len(passed)} of {len(totals)} companies pass** ({pct(len(passed) / len(totals))}). "
                "A dimension marked n/a counts as not meeting a rule.", ""]
        for rule in rules:
            pool = "any dimension" if rule.get("dimensions", "all") == "all" else ", ".join(rule["dimensions"])
            out.append(f"- At least {rule['min_count']} scoring {rule['score_at_least']} or more, from {pool}")

    for col in config.get("group_columns", []):
        groups = {}
        for slug, t in totals.items():
            groups.setdefault(sample.get(slug, {}).get(col, "").strip() or "(blank)", []).append((slug, t))
        out += ["", f"## By {col}", "",
                f"Groups under {min_group} companies are listed with their size only.", "",
                "| Group | Companies | Mean total | Pass rate |", "|---|---|---|---|"]
        for g, members in sorted(groups.items(), key=lambda x: -len(x[1])):
            n = len(members)
            if n < min_group:
                out.append(f"| {g} | {n} | too few to report | too few to report |")
                continue
            vals = [t["pct"] for _, t in members if t["pct"] is not None]
            rate = (pct(sum(1 for _, t in members if passes(t["scores"], rules, ids)) / n)
                    if rules else "no threshold set")
            out.append(f"| {g} | {n} | {pct(statistics.mean(vals)) if vals else 'n/a'} | {rate} |")

    out += ["", "## Agreement between the two raters", "",
            f"- **Pairs where both gave a score:** {stats['pairs_both_scored']} of {stats['pairs_total']}",
            f"- **Exact agreement:** {pct(stats['exact_agreement'])}",
            f"- **Within one point:** {pct(stats['within_one'])}",
            f"- **Weighted kappa:** {stats['weighted_kappa']} ({kappa_words(stats['weighted_kappa'])})",
            f"- **Judge scored lower / higher:** {stats['judge_lower']} / {stats['judge_higher']}",
            "", "Both raters are AI models. Say which models when you publish, and add a human check "
            "(a second person scoring some companies blind) if you can."]

    audit = DATA / "audit.csv"
    if audit.exists():
        rows = read_csv(audit)
        checked = [r for r in rows if r.get("result", "").strip()]
        out += ["", "## Hand audit", "",
                f"{len(checked)} of {len(rows)} randomly picked companies checked by hand."]
        for r in checked:
            out.append(f"- {r['slug']}: {r['result']}" + (f" ({r['note']})" if r.get("note") else ""))

    preds = predictions_list()
    if preds:
        out += ["", "## Your predictions", "", "Mark each one: called it, missed it, or can't tell.", ""]
        out += [f"- [ ] {p}" for p in preds]

    (DATA / "summary.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Wrote data/results.csv ({len(results)} rows) and data/summary.md.")


if __name__ == "__main__":
    main()
