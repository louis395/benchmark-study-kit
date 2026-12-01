"""Check the study files are ready before any data is collected.

Usage: python3 scripts/check.py
Exit code 0 when everything passes, 1 otherwise.
"""
import json
import re
import sys

from common import (DATE_RE, ID_RE, SLUG_RE, STUDY, load_config, load_pages,
                    load_sample, read_text, rubric_dimensions, rubric_shared_scale,
                    rubric_text, rubric_version)

problems = []
notes = []


def bad(msg):
    problems.append(msg)


def section(text, heading):
    m = re.search(rf"(?ms)^##\s+{re.escape(heading)}\s*$(.*?)(?=^##\s|\Z)", text)
    return m.group(1) if m else ""


def filled_items(block):
    """Numbered list items with real text (not blank, not an 'Example' placeholder)."""
    items = re.findall(r"(?m)^[ \t]*\d+\.[ \t]*(.*)$", block)
    return [i for i in items if i.strip() and not i.strip().lower().startswith("example")]


def check_predictions():
    text = read_text(STUDY / "predictions.md")
    m = re.search(r"\*\*Date written:\*\*\s*(\S*)", text)
    if not m or not DATE_RE.fullmatch(m.group(1)):
        bad("predictions.md: add a real date (YYYY-MM-DD) after 'Date written', then commit the file. "
            "Predictions must be dated before you collect data.")
    if not filled_items(section(text, "Predictions")):
        bad("predictions.md: write at least one numbered prediction of your own under '## Predictions'.")


def check_definitions():
    text = read_text(STUDY / "definitions.md")
    if not re.search(r"(?m)^- \[[xX]\]", text):
        bad("definitions.md: tick one study type, like this: - [x]")
    for heading in ("Counts", "Doesn't count"):
        n = len(filled_items(section(text, heading)))
        if n < 5:
            bad(f"definitions.md: '{heading}' has {n} real examples. Add 5.")


def check_rubric():
    text = rubric_text()
    if not rubric_version(text):
        bad("rubric.md: add a version, like this: **Version:** 0.1")
    m = re.search(r"\*\*Date locked:\*\*\s*(\S*)", text)
    if not m or not DATE_RE.fullmatch(m.group(1)):
        bad("rubric.md: add a real date after 'Date locked'.")
    dims = rubric_dimensions(text)
    if not dims:
        bad("rubric.md: no dimensions found. Each one needs a '### ' heading and an '**ID:**' line.")
        return []
    ids = [d["id"] for d in dims]
    for d in dims:
        if not ID_RE.fullmatch(d["id"]):
            bad(f"rubric.md: ID '{d['id']}' must be lowercase letters, numbers, and underscores only.")
        if "[" in d["name"]:
            bad(f"rubric.md: dimension '{d['id']}' still has a placeholder name: {d['name']}")
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        bad(f"rubric.md: ID '{dup}' is used more than once.")
    shared = rubric_shared_scale(text)
    for d in dims:
        rows = shared if d["shared"] and not d["rows"] else d["rows"]
        where = "the shared '## Scale' table" if rows is shared else "its own table"
        missing = [s for s in range(4) if not rows.get(s)]
        if missing:
            bad(f"rubric.md: dimension '{d['id']}' uses {where}, which has no definition for "
                f"score {', '.join(map(str, missing))}. Fill it in, or add '**Scale:** shared'.")
    return ids


def check_sample(config):
    rows = load_sample()
    if not rows:
        bad("sample.csv: no companies yet.")
        return []
    cols = rows[0].keys()
    for col in ("slug", "website"):
        if col not in cols:
            bad(f"sample.csv: missing the '{col}' column.")
    slugs = [r.get("slug", "").strip() for r in rows]
    for s in slugs:
        if not SLUG_RE.fullmatch(s):
            bad(f"sample.csv: slug '{s}' must be lowercase letters, numbers, and hyphens, with no spaces.")
    for dup in sorted({s for s in slugs if slugs.count(s) > 1}):
        bad(f"sample.csv: slug '{dup}' appears more than once.")
    for r in rows:
        if not r.get("website", "").startswith(("http://", "https://")):
            bad(f"sample.csv: '{r.get('slug')}' needs a website starting with https://")
        if r.get("slug") == "acme" or "example.com" in r.get("website", ""):
            bad("sample.csv: delete the example 'acme' row.")
    for col in config.get("group_columns", []):
        if col not in cols:
            bad(f"study.json: group column '{col}' isn't a column in sample.csv.")
    return slugs


def check_pages():
    rows = load_pages()
    if not rows:
        bad("pages.csv: list at least one page (label and path).")
    labels = [r.get("label", "").strip() for r in rows]
    for r in rows:
        if not SLUG_RE.fullmatch(r.get("label", "").strip()):
            bad(f"pages.csv: label '{r.get('label')}' must be lowercase letters, numbers, and hyphens.")
        if not r.get("path", "").strip():
            bad(f"pages.csv: page '{r.get('label')}' has no path. Use / for the homepage.")
        years = (r.get("wayback_years") or "").strip()
        if years and not years.replace(".", "", 1).isdigit():
            bad(f"pages.csv: wayback_years for '{r.get('label')}' must be a number or blank.")
    for dup in sorted({x for x in labels if labels.count(x) > 1}):
        bad(f"pages.csv: label '{dup}' appears more than once.")


def check_config(ids):
    try:
        config = load_config()
    except json.JSONDecodeError as e:
        bad(f"study.json: not valid JSON ({e}).")
        return {}
    mgs = config.get("min_group_size", 15)
    if not isinstance(mgs, int) or mgs < 1:
        bad("study.json: min_group_size must be a whole number.")
    for i, rule in enumerate(config.get("threshold", [])):
        if not isinstance(rule.get("min_count"), int) or rule.get("score_at_least") not in (1, 2, 3):
            bad(f"study.json: threshold rule {i + 1} needs min_count (a number) and score_at_least (1, 2, or 3).")
        dims = rule.get("dimensions", "all")
        if dims != "all":
            for d in dims:
                if d not in ids:
                    bad(f"study.json: threshold rule {i + 1} names '{d}', which isn't a rubric ID.")
    return config


def main():
    check_predictions()
    check_definitions()
    ids = check_rubric()
    config = check_config(ids)
    slugs = check_sample(config)
    check_pages()

    print(f"Rubric version: {rubric_version() or 'missing'}")
    print(f"Dimensions: {', '.join(ids) if ids else 'none'}")
    print(f"Companies: {len(slugs)}")
    if problems:
        print(f"\nFAIL: {len(problems)} thing(s) to fix")
        for p in problems:
            print(f"  - {p}")
        sys.exit(1)
    print("\nPASS: ready to pilot.")


if __name__ == "__main__":
    main()
