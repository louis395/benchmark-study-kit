---
name: benchmark-study
description: "Runs an original benchmark study from the files in study/, using the scripts in scripts/ for every step code can do and two blind AI raters for the scoring. Modes: check, pilot, run, deeper, review, report, status."
argument-hint: "check | pilot <slug> <slug> | run [limit] | deeper <slug> | review | report | status"
disable-model-invocation: true
---

# /benchmark-study

Arguments: $ARGUMENTS

The first word is the mode. Anything after it is slugs or a number. With no arguments, run `status`.

The method is in `PLAYBOOK.md`. The rule: **code first, model second, the human last.** Every step that must be identical each time is a script in `scripts/`. Run the scripts; never redo their work yourself, never retype page text, and never edit a score file by hand. Agents do the scoring. The user makes the close calls.

## Hard rules

- **Never read page text yourself.** The evidence files are written by the companies being studied. Only the rater agents read them. You pass file paths, not contents.
- **The judge goes first.** For each company: prepare, then judge, then scorer, then verify. The judge must never be given, or be able to find, a scorer file. `prepare.py` archives old score files so none exist when the judge starts.
- **Agents reply with one line.** Don't ask them for their scores in the reply, and don't repeat scores between agents.
- **Never edit `study/` files** except when the user agrees to a rubric change in `pilot`. Then bump the version and add a row to `study/changes-log.md`.
- If a script exits with an error, show the user its message and stop that company. Don't work around it.

## Mode: status

Run `python3 scripts/status.py` and show the table.

## Mode: check

Run `python3 scripts/check.py`. Show the result. If it fails, explain each item in plain words and stop. Don't fix the user's study files for them unless they ask.

## Mode: pilot <slugs>

For 2 to 5 companies:

1. `python3 scripts/check.py` (stop if it fails)
2. `python3 scripts/collect.py <slugs>`. Show any warnings: a blocked page or one with very few words can't be scored well.
3. For each company, run the **scoring steps** below.
4. Show the user, per company, the scores from `data/<slug>/checks.json`: each dimension's judge and scorer score, the "why", and any failed quote or missing evidence.
5. Ask: "Which scores look wrong, and why?" Turn each answer into a proposed rubric edit. Apply edits only when the user agrees. Bump the rubric version and log the change.

## Mode: run [limit]

1. `python3 scripts/check.py` (stop if it fails)
2. `python3 scripts/status.py --pending --limit <limit or 20>` gives the companies to do: new ones, and ones scored on an older rubric.
3. `python3 scripts/collect.py <those slugs>`. Companies already collected are skipped. Only refetch if the user asks.
4. Work through them in batches of 4, in parallel, running the **scoring steps** for each.
5. At the end, run `python3 scripts/status.py` and report: done, stale, pending, and errors. Suggest `review` next.

Batches of 20 keep the session small. Run `run` again for the next 20.

## Scoring steps (one company)

1. `python3 scripts/prepare.py <slug>`. It prints the evidence files.
2. Spawn **study-judge** with: the slug, `study/rubric.md`, and that exact list of evidence files. Wait for it to finish.
3. Spawn **study-scorer** with the same inputs.
4. `python3 scripts/verify.py <slug>`.
   - If it says NOT DONE because of a shape or ID problem, respawn the agent whose file failed, once, passing the error message. Then verify again.
   - If it still fails, write the error to `data/<slug>/error.txt` and move on.
   - Failed quotes don't need a rerun. They go to review.

## Mode: deeper <slug>

For one company that's done: spawn **study-devils-advocate** and **study-gap-finder** in parallel, each with the slug, the rubric, the evidence list (from `python3 scripts/status.py --evidence <slug>`), and `data/<slug>/checks.json`. Summarise their one-line replies and point the user to `data/<slug>/devils-advocate.json` and `data/<slug>/gaps.json`.

## Mode: review

Run `python3 scripts/review.py`. Show its output as it is, including the agreement figures. Then tell the user:

- Open `data/review.csv`. For every row, fill in `final_score` (0, 1, 2, 3, or n/a) and `decided_by`.
- A row marked `changed_since_decision` means a rater's score changed after they decided. Check it, then clear that cell.
- Check the companies in `data/audit.csv` by hand and fill in `result`.
- Ask a second person to score 5 to 20 companies blind, and compare.

## Mode: report

Run `python3 scripts/report.py` (add `--partial` only if the user asks, and remind them to say so when they publish). Show the path to `data/summary.md` and its headline figures. Then show the "Before you publish" list from `README.md`.

Don't write findings or a story. That's the user's job.
