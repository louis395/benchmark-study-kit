"""Build the human review sheet and measure how often the two raters agreed.

Usage: python3 scripts/review.py

Writes:
  data/review.csv     one row per company and dimension that needs your decision
  data/agreement.json the agreement figures (also printed)
  data/audit.csv      a random sample of companies to check by hand (created once)

A row goes to review when any of these is true:
  disagree       judge and scorer gave different scores
  na_mismatch    one gave n/a and the other a score
  unsure         either rater marked itself unsure
  quote_failed   a quote wasn't found on the page, was too short, or a screenshot is missing
  no_evidence    a score above 0 has no evidence that checks out
  score_3        a 3 always gets a human look against competitors

Running it again keeps every decision you've already made. If a rater's score has
changed since you decided, the row is marked changed_since_decision = yes.
"""
import json
import math
import random

from common import (DATA, done_state, load_sample, read_csv, read_text, rubric_ids,
                    rubric_sha, rubric_version, write_csv)

FIELDS = ["slug", "dimension", "judge_score", "scorer_score", "flags", "judge_why",
          "scorer_why", "final_score", "decided_by", "note", "changed_since_decision"]
DECISION_FIELDS = ("final_score", "decided_by", "note")


def ready_slugs():
    version, sha = rubric_version(), rubric_sha()
    slugs = [r["slug"].strip() for r in load_sample()]
    ready = [s for s in slugs if done_state(s, version, sha) == "done"]
    return ready, [s for s in slugs if s not in ready]


def load_pairs(slugs):
    """{(slug, id): (judge_entry, scorer_entry)} from each company's checks.json."""
    ids = rubric_ids()
    pairs = {}
    for slug in slugs:
        checks = json.loads(read_text(DATA / slug / "checks.json"))
        judge, scorer = checks["raters"]["judge"], checks["raters"]["scorer"]
        for i in ids:
            pairs[(slug, i)] = (judge[i], scorer[i])
    return pairs


def num(score):
    return score if isinstance(score, int) else None


def flags_for(judge, scorer):
    j, s = num(judge["score"]), num(scorer["score"])
    flags = []
    if j is not None and s is not None and j != s:
        flags.append("disagree")
    if (j is None) != (s is None):
        flags.append("na_mismatch")
    if judge["unsure"] or scorer["unsure"]:
        flags.append("unsure")
    if judge["quote_failed"] or scorer["quote_failed"]:
        flags.append("quote_failed")
    if judge["no_evidence"] or scorer["no_evidence"]:
        flags.append("no_evidence")
    if 3 in (j, s):
        flags.append("score_3")
    return flags


def weighted_kappa(pairs, k=4):
    """Cohen's kappa with quadratic weights for 0 to 3 scores. None if undefined."""
    n = len(pairs)
    if n == 0:
        return None
    obs = [[0] * k for _ in range(k)]
    for a, b in pairs:
        obs[a][b] += 1
    rows = [sum(obs[i]) for i in range(k)]
    cols = [sum(obs[i][j] for i in range(k)) for j in range(k)]
    num_, den = 0.0, 0.0
    for i in range(k):
        for j in range(k):
            w = (i - j) ** 2 / (k - 1) ** 2
            num_ += w * obs[i][j]
            den += w * rows[i] * cols[j] / n
    return None if den == 0 else round(1 - num_ / den, 3)


def agreement(pairs):
    both = [(num(j["score"]), num(s["score"])) for j, s in pairs.values()
            if num(j["score"]) is not None and num(s["score"]) is not None]
    n = len(both)
    stats = {
        "pairs_total": len(pairs),
        "pairs_both_scored": n,
        "both_na": sum(1 for j, s in pairs.values() if num(j["score"]) is None and num(s["score"]) is None),
        "one_na": sum(1 for j, s in pairs.values() if (num(j["score"]) is None) != (num(s["score"]) is None)),
        "exact_agreement": round(sum(a == b for a, b in both) / n, 3) if n else None,
        "within_one": round(sum(abs(a - b) <= 1 for a, b in both) / n, 3) if n else None,
        "judge_lower": sum(a < b for a, b in both),
        "judge_higher": sum(a > b for a, b in both),
        "weighted_kappa": weighted_kappa(both),
    }
    return stats


def kappa_words(k):
    if k is None:
        return "not enough data"
    if k < 0:
        return "worse than chance"
    for limit, word in ((0.2, "slight"), (0.4, "fair"), (0.6, "moderate"), (0.8, "substantial")):
        if k <= limit:
            return word
    return "almost perfect"


def main():
    ready, not_ready = ready_slugs()
    if not ready:
        print("No companies are done yet. Run the scoring and verify steps first.")
        return
    pairs = load_pairs(ready)

    path = DATA / "review.csv"
    old = {(r["slug"], r["dimension"]): r for r in read_csv(path)} if path.exists() else {}
    rows = []
    for (slug, dim), (judge, scorer) in pairs.items():
        flags = flags_for(judge, scorer)
        prev = old.get((slug, dim))
        decided = prev and prev.get("final_score", "").strip()
        if not flags and not decided:
            continue
        row = {"slug": slug, "dimension": dim,
               "judge_score": judge["score"], "scorer_score": scorer["score"],
               "flags": " ".join(flags) or "none now",
               "judge_why": judge["why"], "scorer_why": scorer["why"],
               "final_score": "", "decided_by": "", "note": "", "changed_since_decision": ""}
        if prev:
            for f in DECISION_FIELDS + ("changed_since_decision",):
                row[f] = prev.get(f, "")
            if decided and (str(prev.get("judge_score")) != str(judge["score"])
                            or str(prev.get("scorer_score")) != str(scorer["score"])):
                row["changed_since_decision"] = "yes"
        rows.append(row)
    rows.sort(key=lambda r: (r["slug"], r["dimension"]))
    write_csv(path, rows, FIELDS)

    stats = agreement(pairs)
    stats["companies"] = len(ready)
    (DATA / "agreement.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")

    audit = DATA / "audit.csv"
    if not audit.exists():
        pool = sorted(ready)
        k = min(len(pool), max(5, math.ceil(len(pool) * 0.1)))
        random.seed(42)
        picked = sorted(random.sample(pool, k))
        write_csv(audit, [{"slug": s} for s in picked], ["slug", "checked_by", "result", "note"])
        audit_msg = f"created data/audit.csv with {k} random companies to check by hand"
    else:
        audit_msg = "data/audit.csv already exists, left as it is"

    open_rows = sum(1 for r in rows if not r["final_score"].strip())
    changed = sum(1 for r in rows if r["changed_since_decision"] == "yes")
    pct = lambda x: "n/a" if x is None else f"{x * 100:.0f}%"
    print(f"Companies reviewed: {len(ready)}" + (f" ({len(not_ready)} not done yet)" if not_ready else ""))
    print(f"Rows in data/review.csv: {len(rows)} ({open_rows} still need a final_score"
          + (f", {changed} changed since you decided" if changed else "") + ")")
    print("\nAgreement between judge and scorer (publish these):")
    print(f"  pairs where both gave a score: {stats['pairs_both_scored']} of {stats['pairs_total']}")
    print(f"  exact agreement: {pct(stats['exact_agreement'])}")
    print(f"  within one point: {pct(stats['within_one'])}")
    print(f"  weighted kappa: {stats['weighted_kappa']} ({kappa_words(stats['weighted_kappa'])})")
    print(f"  judge scored lower {stats['judge_lower']} times, higher {stats['judge_higher']} times")
    print(f"  both n/a: {stats['both_na']}, only one n/a: {stats['one_na']}")
    print(f"\n{audit_msg}.")
    print("Next: fill in final_score (0, 1, 2, 3, or n/a) and decided_by for every row in data/review.csv.")
    print("Also ask a second person to score some companies blind, and compare.")


if __name__ == "__main__":
    main()
