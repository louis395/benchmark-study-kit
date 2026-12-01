# Rubric

**Version:** 0.1
**Date locked:** YYYY-MM-DD
**Based on:** (name the research you borrowed from)

Keep the scale short and every definition to one plain sentence. Each score needs one real example. Bump the version every time you change it, and log the change in `changes-log.md`. The scripts notice when the rubric changes and mark already-scored companies as stale, so they get rescored.

## Scale

The shared scale. A dimension can use it by adding `**Scale:** shared`, or define its own table.

| Score | Meaning |
|---|---|
| **0** | Absent, or a pure default |
| **1** | Present, but the same as everyone else in the category |
| **2** | Present, consistent, and stable over time |
| **3** | All of 2, plus clearly different from named competitors |

Adapt the wording to your study. Keep 0 to 3: the scripts expect it.

## Dimensions

Copy the block below once per dimension. Three to eight dimensions is plenty.

Every dimension needs an **ID**: short, lowercase, with underscores instead of spaces (for example `tagline` or `visual_device`). The AI raters and the scripts use the ID to match scores, so don't change it once scoring has started.

### Dimension 1: [name]

**ID:** dimension_1
**What we look at:** which pages from `pages.csv` (for example `home`, `about`, `home-wayback`).

| Score | Definition | Real example |
|---|---|---|
| 0 | | |
| 1 | | |
| 2 | | |
| 3 | | |

**Edge cases:**

- (add each edge case and its ruling here)

## Rules that apply to every dimension

- **No evidence, no score.** Every score above 0 needs at least one exact quote or a named screenshot.
- **"Can't check" is not 0.** If the surface isn't in the evidence (a login wall, a dead page), score `n/a`. It's left out of totals.
- **A 3 needs a comparison.** Don't call something distinctive from memory. Put 5 to 8 competitors side by side first.
- **When unsure, score lower** and mark it unsure. It goes to human review.

See [`examples/distinctiveness/rubric.md`](../examples/distinctiveness/rubric.md) for a filled-in example.
