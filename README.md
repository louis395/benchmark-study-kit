# Benchmark Study Kit

A kit for running your own original benchmark study: score a set of companies, count a whole market, or compare two versions of the same thing. AI does most of the collecting and first-pass scoring. Code checks the AI's work. You keep the calls that decide the finding.

Built by [Louis Grenier](https://stfo.io) from three studies he ran in 2026, including [SaaS Lost in Translation](https://stfo.io/research/saas-website-localization-study). The full method, with what worked and what broke, is in [PLAYBOOK.md](PLAYBOOK.md).

> **The smallest version you can run in two weeks:** 20 companies, a rubric with 3 or 4 dimensions, screenshots by hand, [Prompt B](prompts/b-score-one-company.md) in a fresh chat per company, [Prompt C](prompts/c-argue-the-score-down.md) in a model from another company, and you on the close calls. Ask a colleague to score 5 of them blind, and publish how often you agreed.

## Start here

1. **Make your own copy.** Click **Use this template** at the top of this page. **Choose Private.** Your study files will name your clients, prospects, and competitors.
   - No GitHub? Click **Code**, then **Download ZIP**, and work from the files.
2. **Skim the 15-step table** at the top of [PLAYBOOK.md](PLAYBOOK.md) (2 minutes). Read each step in full when you get to it.
3. **Fill in the study files** in [`study/`](study/), in this order:
   - [`predictions.md`](study/predictions.md): what you believe and what you expect, dated. Do this before you collect anything.
   - [`definitions.md`](study/definitions.md): what counts and what doesn't.
   - [`rubric.md`](study/rubric.md): your scoring scale.
   - [`sample.csv`](study/sample.csv): one row per company (columns explained below).
4. **Pick a track.**

## Track 1: no code

You need a spreadsheet, a chat window (Claude, ChatGPT, or Gemini), and a full-page screenshot extension. Good for 20 to 30 companies.

1. Import `study/sample.csv` into Google Sheets or Excel.
2. Draft your long list with [Prompt A](prompts/a-draft-long-list.md), then check every row by hand.
3. Save each company's screenshots and page text into one folder. Put the date in the file name.
4. Score each company in a **fresh chat** with [Prompt B](prompts/b-score-one-company.md). Paste the answer into your sheet.
5. Check every quote with Ctrl+F on the real page.
6. Paste the same evidence into a model from **another company** with [Prompt C](prompts/c-argue-the-score-down.md). Compare the two scores.
7. Make the close calls yourself. Ask a colleague to score some companies blind and note how often you agreed.
8. Before you publish, run the draft through [Prompt D](prompts/d-critique-panel.md).

## Track 2: Claude Code

You need [Claude Code](https://claude.com/claude-code) and Python 3.9 or newer. The scripts use only Python's standard library, so there's nothing to install. Good for 50 companies and up.

```
git clone <your copy's URL>
cd <folder>
claude
```

Then fill in two more files:

- [`study/pages.csv`](study/pages.csv): the pages to collect for every company (for example `/`, `/about`, `/pricing`). Put a number in `wayback_years` to also collect the Wayback Machine copy from that many years ago, so the rubric can check what's stable over time.
- [`study/study.json`](study/study.json): which `sample.csv` columns to compare groups by, the smallest group you'll report on, and your pass threshold (optional).

Then, in Claude Code:

| Command | What it does |
|---|---|
| `/benchmark-study check` | Checks your study files. Refuses to go on until your predictions are dated. |
| `/benchmark-study pilot <slug> <slug>` | Collects and scores 2 to 5 companies, then helps you fix the rubric. This is your rehearsal. |
| `/benchmark-study run` | Collects and scores the next 20 companies. Run it again for the next 20. Rescores any company scored on an older rubric. |
| `/benchmark-study deeper <slug>` | Runs a devil's advocate and a gap-finder on one company. |
| `/benchmark-study review` | Builds `data/review.csv` with every borderline score, and prints how often the two raters agreed. |
| `/benchmark-study report` | Turns your final scores into `data/results.csv` and `data/summary.md`, with group sizes. |
| `/benchmark-study status` | Shows where every company is. |

Claude Code asks before it runs each script. Choose the option to allow `python3 scripts/...` for this project, and it stops asking.

### How the scoring works

For each company:

1. **`collect.py`** saves the raw HTML and the visible text of each page in `pages.csv`, plus Wayback copies. It respects `robots.txt` and waits between requests.
2. **The judge** (an AI agent) scores first, strictly, from the evidence files only.
3. **The scorer** (an AI agent on a different model) scores the same evidence. Neither sees the other's work.
4. **`verify.py`** checks both: the right dimension IDs, valid scores, every quote really on the page, every screenshot real, and no score above 0 without evidence.
5. **`review.py`** sends every disagreement, unsure score, failed quote, and 3 to you, and measures agreement.
6. **`report.py`** uses your decisions plus the scores both raters agreed on. It won't run while any decision is blank.

If you change the rubric, every company scored on the old version is marked stale and rescored on the next `run`. Old score files are archived, never deleted.

**Screenshots:** the scripts collect text. For visual dimensions (logo, colour, typography), add screenshots to `data/<slug>/screenshots/` yourself, or connect a browser tool to Claude Code. The raters can read PNG and JPG files.

### The scripts on their own

Everything the skill does, you can run by hand:

```
python3 scripts/check.py
python3 scripts/collect.py acme globex     # or --all
python3 scripts/status.py
python3 scripts/prepare.py acme            # before scoring: archives old scores, lists evidence
python3 scripts/verify.py acme             # after both raters have written their files
python3 scripts/review.py
python3 scripts/report.py
```

## The columns in sample.csv

| Column | Required | What it is |
|---|---|---|
| `slug` | Yes | A short ID: lowercase letters, numbers, and hyphens, no spaces (for example `acme-corp`). Used as the folder name. |
| `website` | Yes | The homepage, starting with `https://` |
| `name` | No | The company's name |
| `linkedin_url` | No | For your reference. The scripts don't use it. |
| `category`, `region` | No | Anything you'll compare groups by. List them in `study.json`. |
| `founded`, `headcount` | No | For checking your sample rules |
| `group` | No | Any other grouping, for example `ai-first` or `pre-ai` |
| `notes` | No | Anything else |

Add any columns you like.

## Data, terms, and privacy

- **Keep your copy private** while the study runs. Your files name clients, prospects, and competitors.
- **Respect each site's terms.** `collect.py` follows `robots.txt` and never logs in. Many sites, LinkedIn included, ban scraping in their terms. Don't use third-party scrapers on them.
- **Be careful with personal data.** If you collect anything about named people (executives, staff), data protection law such as the GDPR applies in the EU. Collect less than you think you need.
- **`data/` stays on your machine.** It's in `.gitignore`. Don't republish other companies' pages or screenshots in bulk. Publish your scores and short quotes.

## Before you publish your study

- Publish your rubric, its version, and the dates of the run.
- Name the models you used for the judge and the scorer.
- Publish the agreement figures from `review`, and your hand audit.
- List every rule you changed after seeing data (`study/changes-log.md`).
- Say who paid, and what you sell.

## What's in the repo

```
README.md          you are here
PLAYBOOK.md        the full method: 15 steps, 3 studies, what broke
study/             your study (edit these)
prompts/           prompts A to D for the no-code track
scripts/           the code that collects, checks, and counts
examples/          a real rubric, a real definitions file, and a worked example
.claude/           the Claude Code skill and its four agents
data/              created as you run (one folder per company)
```

## Credit and license

Your own study files, data, and findings are yours. Credit is only needed when you republish or adapt this method or these templates:

> Based on the Benchmark Study Kit by Louis Grenier (stfo.io), CC BY 4.0.

- **Written content** (PLAYBOOK.md, README.md, `study/`, `prompts/`, `examples/`): [CC BY 4.0](LICENSE).
- **Code** (`scripts/` and `.claude/`): [MIT](LICENSE-CODE).

Company names in the examples are their owners' trademarks.
