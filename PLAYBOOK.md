# The original benchmark study playbook

How to run a study that counts and scores a whole market, with AI doing most of the collecting and first-pass scoring, and numbers you can still defend when someone pushes back.

The templates, prompts, and scripts that go with it are described in the [README](README.md).

## What's in here

- **The rule** that decides who does what: code, models, or you.
- **15 steps in 4 phases**, each with what to do, why, a no-code version, and how it played out in three real studies.
- **Four prompts** to copy, in [`prompts/`](prompts/).
- **A time and cost guide** from the real runs.
- **What AI was good at, what it wasn't**, and a log of what broke.

## The three studies behind it

| Study | Question | Type | Scale |
|---|---|---|---|
| **State of B2B Brand Distinctiveness** | Are B2B tech brands beige? | **Score a sample** | 100 companies, 8 brand assets each |
| **B2B Mascot Census** | How many real mascots does B2B have? | **Count a whole market** | About 1,000 candidates, 105 mascots kept |
| **SaaS Lost in Translation** | Does a brand stay itself in another language? | **Compare versions of the same thing** | 97 companies, 157 language pairs |

Each study fed the next. The first found the character slot almost empty (only 14% of brands scored 2 or better on it), so the second went and counted mascots. The third reused the first study's categories and one of its stats: of 80 companies we could reach, 46 (57%) had no second language at all. Weglot, a website translation company, sponsored the third.

## The rule

Every task goes to one of three owners.

- **Code** for anything that has to come out identical 100 times: fetching pages, taking screenshots, sorting evidence, merging files, counting, and drawing charts.
- **Models** for judgement that's narrow enough to check: "is this a mascot?", "what's the colour palette?", "does this French line keep the brand's enemy?"
- **You** for anything that decides the finding: the question, the rubric, the close calls, the "so what", and the voice.

The translation study wrote it down as a design rule: **code first, model second.** If code can do it, code does it, and a model only sees what's left.

## Two ways to run it

- **No-code track:** a spreadsheet, a chat window (Claude or ChatGPT), and screenshots you take yourself. Good for 20 to 30 companies.
- **Code track:** Claude Code running agents in parallel, plus Python scripts and a few paid data tools. Good for 50 and up. All three studies used this.

Every step below has a no-code version.

## The 15 steps

| Phase | Step | Owner |
|---|---|---|
| **1. Design** | 1. Pick a fight and write down your predictions | You |
| | 2. Pick your study type and define what counts | You |
| | 3. Build a sample you can defend | Model drafts, code checks, you approve |
| | 4. Write the rubric before you see the data | You |
| **2. Prove it small** | 5. Pilot, then rehearse with a go or no-go gate | You, code, and models |
| **3. Run** | 6. One row in, one file out | Code |
| | 7. Collect with code | Code |
| | 8. Score with narrow models | Models, checked by code |
| | 9. Attack the scores with a second model | Models |
| | 10. Make the close calls and measure agreement | You, plus a second human if you can |
| | 11. Lock the data and keep one rebuild button | Code |
| **4. Publish** | 12. Find the story and state the limits | You |
| | 13. Put the draft through a critique panel | Models, then you |
| | 14. Publish the method and disclose your interests | You |
| | 15. Ship it in pieces and point at the next study | You |

---

## Phase 1: Design

### Step 1. Pick a fight and write down your predictions

**Do this:**
- Write one sentence you believe and could be wrong about.
- Write 2 or 3 predictions with numbers, and date the file.

**Why:** a study without a claim turns into a spreadsheet. Dated predictions let you, and your readers, tell the findings you called apart from the ones that surprised you.

**No code:** a dated note in your docs. That's it.

**In the studies:**
- **Distinctiveness:** for over ten years I'd argued that B2B tech brands neglect distinctiveness, with zero data. The rubric predicted that 5 to 12% of companies would pass its threshold. **9 of 100 did.**
- **Mascots:** the belief was "the rarest asset is the stickiest". I expected more mascots than I found.
- **Translation:** I predicted voice would be the first thing lost in translation. It was. To be straight about it: a buggy rehearsal had already hinted at that before I wrote it down (see Step 5). A planned comparison of translation tools couldn't run at all (see Step 12).

**Be precise about what you call it.** My predictions sit in dated files in my own workspace, not on a public register. Say "dated in advance", and keep "pre-registered" for the real thing.

### Step 2. Pick your study type and define what counts

**Do this:**
- Pick one of three types:
  - **Score a sample:** rate a set of companies on a rubric. "How distinctive are B2B brands?"
  - **Count a whole market:** find every instance of something. "How many B2B mascots exist?"
  - **Compare versions:** score the same thing in two forms. "Does the brand survive translation?"
- Write down what counts, what doesn't, and the edge cases.

**Why:** most fights about a study's numbers are really fights about a definition. Settle them before a model has to guess.

**No code:** a one-page definitions doc with 5 "counts" examples and 5 "doesn't count" examples.

**In the studies:**
- **Mascots:** a mascot is a recurring character. Logo glyphs with a name bolted on, founder faces, agencies, and brands that aren't B2B were cut. Open-source mascots (the Go Gopher, Tux) were kept but counted separately (68 commercial, 37 open-source), because lumping them in would have flattered B2B marketing.
- **Translation:** "has a second language" needed a test code could run. For example, hreflang tags (code that tells search engines which language a page is in) or language folders in the web address. A "facade" (a translated homepage with nothing behind it) got its own label and a cap on its score.

### Step 3. Build a sample you can defend

**Do this:**
- Set the rules: size, region, category, and age.
- Let a model draft a long list, then check every candidate against the rules.
- Name your conflicts of interest and cut them.
- Write down where the final sample drifted from the plan.

**Why:** the first question any sharp reader asks is "why these companies?"

**No code:** ask a model for 3 times as many candidates as you need ([Prompt A](prompts/a-draft-long-list.md)). Then check each one by hand against your rules in a spreadsheet.

**Watch out:** a model-drafted list leans towards famous, English-speaking, easy-to-find brands. Say which way your list probably leans.

**In the studies:**
- **Distinctiveness:** the plan was 8 categories, matched groups of 6, under 2,000 staff, and mega-caps like Salesforce and HubSpot left out. **What I actually ran drifted:** 100 companies across 9 categories, 59 that scaled before AI and 41 from the AI era, and 12 companies over the staff cap. One of those is Wiz, the only brand that reached the top band. If you drift, say so.
- **Translation:** 100 SaaS companies with 50 to 1,000 staff and at least one second language (97 were scored: 3 were excluded during the run, including one that removed its translated site). Claude suggested about 230 candidates over two rounds, and a screening script checked every site for real language versions. Final mix: 50 Europe, 20 US, 13 Asia, 12 Latin America, and 5 Canada. Companies with a commercial tie to me or the sponsor were cut, including a tool I pay for and an active sales prospect.
- **Mascots:** the "sample" is the whole market, so the weak spot is the bottom half of the ratio. 68 commercial mascots against an outside estimate of about 30,000 SaaS companies gives roughly 1 in 441. Treat 68 as a floor (every new search found more) and 30,000 as a rough guess. The honest headline is "rare", with the ratio as an illustration.

### Step 4. Write the rubric before you see the data

**Do this:**
- Pick a scale (0 to 3 works well) and define every score in one plain sentence.
- Add one real example per score.
- Write the edge-case rules now.
- Give it a version number.

**Why:** design the scale after seeing the data, and you'll design it to say what you already think.

**Borrow from real research.** The distinctiveness rubric comes from Jenni Romaniuk's *Building Distinctive Brand Assets*. Don't let a model invent your scale.

**No code:** the same. A rubric is a document.

**In the studies:**
- **Distinctiveness:** 8 assets (logo, visual device, tagline, human identity, sound, colour, typography, and a product signature), each 0 to 3:
  - **0** absent, or a pure default
  - **1** present but the category default (the Inter font, generic blue, "AI-powered platform")
  - **2** consistent on 3 or more surfaces and stable over time
  - **3** all of that, plus clearly different from named competitors
  - "Stable for 2 years" is impossible for a company founded in 2024, so stability means **the shorter of 2 years or half the company's age**.
  - A 3 needs a **benchmark grid**: 5 to 8 competitors side by side, built once per category. Nobody scores "distinct" from memory.
- **Translation:** 4 dimensions per language (positioning, conviction, voice, and visual assets). 0 means it vanished, 1 it blended in, 2 it carried over, and 3 it was rewritten for the market. The core rule: identity (the job, enemy, point of view, voice, and assets) should stay the same everywhere, while proof and examples should adapt. A site that only offers a machine-translation toggle scores 1 with no model call.
- **Mascots:** two yes or no questions ("a real mascot?" and "B2B?") and one instruction: **when unsure, say no.**

---

## Phase 2: Prove it small

### Step 5. Pilot, then rehearse with a go or no-go gate

**Do this:**
- **Pilot:** score 2 to 5 companies by hand. Fix the rubric. Bump the version.
- **Rehearse:** run the whole process on 5 to 10 companies, end to end.
- Before you start, write a pass list (for example: "every quote is on the real page", "no score without evidence").
- Get someone, or a few separate model reviewers, to check the brief, the method, and the code.
- Only scale when the rehearsal passes.

**Why:** a bug at company 5 costs an afternoon. A bug found after publishing costs the study.

**No code:** pilot on 3 companies. Then ask a model from a different company to tear your rubric apart before you score the rest.

**In the studies:**
- **Distinctiveness:** the Linear pilot produced v0.2 (the Inter font scores 1, stability scales with age, and the benchmark grid). A redesign a week later (v0.3) moved paid ads and video to supporting evidence. It also added a distinctive visual device, like Stripe's gradient.
- **Translation** (the most disciplined of the three):
  - Pilots on Pigment and 360Learning gave 12 rubric decisions.
  - A rehearsal on 7 companies ran against a 9-point gate and found 8 defects. **Every fix went into a script.** Nothing was patched by hand.
  - Then four separate reviews (of the brief, the method, the code, and the editorial plan) raised 44 findings. Two would have sunk the study:
    - **The "blind" judge wasn't blind.** Hints from the scorer were leaking into the judge's questions.
    - **A bug only applied the judge's changes to the voice score.** That manufactured a "voice dies first" result in the rehearsal.
  - Fixed, rehearsed again, and approved the same day. My first 13 French judgements were thrown out as contaminated.

---

## Phase 3: Run

### Step 6. One row in, one file out

**Do this:**
- Every company is one row in a spreadsheet with every field the process needs (website, LinkedIn page, category, founding year, staff count).
- Every company produces one evidence file. Everything after reads from that file.

**Why:** when a run breaks halfway, and it will, you can see exactly what exists and rerun only what's missing.

**No code:** one spreadsheet row per company, plus one folder per company for screenshots and notes.

**In the studies:**
- **Distinctiveness:** one command (`audit linear, lattice, benchling`) runs 4 companies at a time, each in its own context, so one company's mess never leaks into another. Each company ends up with one data file and a review page. A recovery script reads what's on disk and reruns only the missing parts. It replaced about 30 commands I used to type by hand.
- **Translation:** 7 waves of about 15 companies, driven by a script that tracks what's done and what's next.

### Step 7. Collect with code

**Do this:**
- Capture every page and screenshot with a tool, and save the date of each capture.
- Never let a model browse freely for evidence.

**Why:** a model browsing on its own sees different things each time. A script sees the same thing, and you can rerun it. And sites change mid-study: one company removed every translated version of its site between the day I locked the sample and the day I fetched it.

**No code:** a full-page screenshot extension, one folder per company, and the date in the file name.

**Tools:**

| Tool | What for | Cost |
|---|---|---|
| **ScreenshotOne** | Full-page retina screenshots, with cookie banners and chat widgets blocked | About 1 credit per page |
| **Apify** | Ready-made scrapers for Wayback Machine snapshots, LinkedIn staff lists, LinkedIn posts, ad libraries, Product Hunt, and Google Images | Fractions of a cent per item |
| **Playwright** | A browser your code drives. Handles crawling plus sites that block simple requests | Free |
| **Wayback Machine** | Proof that an asset has been stable for years | Free, or via Apify |
| **Perplexity** | Checking whether a brand shows up in AI answers about its category | Per query |

**Check the terms first.** Many sites, LinkedIn included, ban scraping in their terms of service. If you collect anything about named people, data protection law such as the GDPR applies in the EU. Collect less than you think you need.

**In the studies:**
- **Distinctiveness:** a discovery step reads the sitemap, picks the 10 key pages, and ranks the company's execs by how often they post on LinkedIn (that's how the "human identity" asset gets found). Then 5 collectors run in parallel: screenshots and page text, about 50 monthly Wayback snapshots over 4 years, LinkedIn ads, Meta ads, and social profiles. Estimated data cost for 100 companies: $50 to $90.
- **Mascots:** a funnel where each pass covers a blind spot of the last:
  1. **Model recall.** Ask Claude to name every B2B mascot. 158 rows, 118 judged real, and 96 after removing duplicates. The Go Gopher alone appeared 6 times under different project names.
  2. **Scrapers.** Product Hunt, Google Images in several languages, and startup directories. 482 candidates, 406 after a filter script.
  3. **Site scan.** Code crawls 9 pages per site, including a deliberately broken address to see the 404 page, looking for character names and illustration styles.
  4. **Blind-spot pass.** Swag, stickers, "meet our mascot" pages, and screenshots of sites whose images have random file names and no descriptions.
  5. **The crowd.** One post in Exit Five, a B2B marketing community.
- **Translation:** code fetched two pages per language with 8 workers in parallel. Fonts, the share of English left on a page, and layout differences were measured in code. 486 screenshots.

### Step 8. Score with narrow models

**Do this:**
- Split the scoring into small jobs: one job per asset.
- Give each job the rubric, the evidence, and a fixed output format ([Prompt B](prompts/b-score-one-company.md)).
- Make the model quote its evidence. Then check with code that every quote really is on the page.

**Why:** a narrow job is easier to check, rerun, and fix. A quote check catches made-up evidence before you publish it.

**No code:** one fresh chat per company, the same prompt every time, and the output pasted into your spreadsheet. Spot-check every quote with Ctrl+F on the page.

**In the studies:**
- **Distinctiveness:** 8 specialist agents per company, one per lens: colour, typography, shapes, characters, copy voice, sound, product UI, and small signature touches. Code then sorts the evidence (which screenshot, quote, or colour swatch belongs to which asset) with no model involved. A writer agent drafts the commentary. About 14 model agents per company, plus reruns.
- **Translation:** three models, three jobs. Claude Haiku summarises the English site (enemy, point of view, and voice). Claude Opus makes **one scoring call per company**, with every language side by side. Claude Sonnet checks visual scores against the screenshots. The design budgeted about a tenth of the first study's model calls. A validator checked every quote character by character against the page: one retry, then a human looks.
- **Mascots:** one Claude agent per candidate. It answers yes or no with a confidence level. Default: when unsure, say no.

### Step 9. Attack the scores with a second model

**Do this:**
- Run a second model whose only job is to argue each score is wrong ([Prompt C](prompts/c-argue-the-score-down.md)).
- Keep it blind: it sees the evidence, never the first score or the first model's reasoning.
- Cap how far it can move a score (one step, for example).
- Use a model from another company for anything you'll publish word for word.

**Why:** models mark generously and agree with themselves. In the translation study, the judge overturned **158 of 628 scores (25%)**, and **148 of those went down.**

**No code:** paste the evidence into a chat from a different company's model and ask it to score blind. Compare the two scores in your sheet.

**In the studies:**
- **Distinctiveness:** 5 reviewer agents attack every company's draft:
  - a **buyer** who skims the page and asks "would I recognise this brand without its name?" (a test in the spirit of Romaniuk's work: an asset has to be arbitrary, so a DNA helix for biotech counts as zero)
  - a **devil's advocate** who argues every score is too generous
  - a **gap-finder** looking for missing evidence
  - a **rubric checker** holding each score to the rubric's exact wording
  - a **render checker** reading the finished page for broken images and scores that contradict the text
  - Reviewers can give orders as well as notes: "retake this screenshot", "scrape this page", or "rerun the character analyst". The system runs them, and the writer rewrites with the findings folded in.
- **Translation:** one blind judge per language sees only pairs of quotes, never the scores. A test fails the build if any 6-word phrase from the scorer's notes reaches a judge.
- **Another company's model checks yours.** The 13 published quotes that depend on judging another language went to 5 models from other companies (GPT, Gemini, Qwen, Mistral, and Grok). Claude was left out because Claude did the scoring. It forced rewording on two companies. One outside model also invented text that wasn't on the page.

**Be honest about what the judge shows.** Scorer and judge agreed on 64% of verdicts. That's "fair" agreement on the standard scale (kappa 0.24), and it's not high. Where they disagreed, the stricter score won. Outside French, both were Claude, and no human checked which one was right.

### Step 10. Make the close calls and measure agreement

**Do this:**
- Score the borderline cases yourself, against the evidence.
- Audit a random sample. Pick it with a fixed random seed so you can't cherry-pick.
- Get a second human to score some companies blind (5 in a 20-company study, 20 in a 100-company study), and publish how often you agreed. This is the step I'd add first next time.

**Why:** readers trust a study because a named person stands behind the close calls. And one human checker, with a stake in the answer, is the biggest limit in all three of my studies.

**No code:** the same. Ask a colleague to score 5 blind, then compare.

**In the studies:**
- **Distinctiveness:** I scored sound by ear for every company. For the visual device and every 2-versus-3 call, an agent scored against the benchmark grid and I reviewed the sheet. My rubric planned a second-rater check on 20 companies. Run yours, and publish the number whatever it is.
- **Mascots:** a review deck with one card per mascot and keep, cut, or fix buttons. I went through all 123 cards and kept 105.
- **Translation:**
  - I judged French myself on a click-through review page, about 310 verdicts.
  - I audited 12 random rows, all of which held. Read that as "no big problem found". 12 rows can't rule out a real error rate.
  - I signed off every French quote that got published.
  - **The facade catch.** A script flagged 8 sites as facades. I opened them myself and found real translated sites behind several. The script had guessed English page addresses under each language folder. The rebuilt check cleared 4, caught 2 new ones, and **moved 64 of 157 rows into a different band.** No model caught it.

### Step 11. Lock the data and keep one rebuild button

**Do this:**
- Keep one master data file.
- Write one command (or one sheet of formulas) that rebuilds every number and chart from it.
- Log every change with a date and a reason.
- Changed a rule after seeing data? Log it. Then say so in the method.

**Why:** numbers drift. In the mascot study, the count read 103, 104, or 105 depending on which file you opened. The old report still says 103.

**No code:** one master spreadsheet, charts that read straight from it, and a "changes" tab.

**In the studies:**
- **Mascots:** one command rebuilds every count, chart, image, and page number from the master spreadsheet. It never rewrites prose. It lists the sentences I need to fix by hand.
- **Translation:** every change goes in one log, under the rule **"never patch a single company by hand."** One rule did change after scoring (how site coverage was checked). The study average moved from 59.0% to 59.2%, and the method note says so.

---

## Phase 4: Publish

### Step 12. Find the story and state the limits

**Do this:**
- Pull 3 to 5 findings, each with a "so what" for the reader.
- Put the group size next to every cut ("US companies, 20 of them").
- Say what didn't work, and what you can't claim.

**Why:** nobody shares a table. They share a finding they can use in an argument at work. And a limit you state yourself costs less than one a critic finds.

**The findings:**
- **Distinctiveness:** 1 company in 100 reached the top "ownable" band (Wiz, 19 out of 24). That's a separate cut from the rubric's pass threshold, which 9 companies met. 19 were recognisable, 78 generic, and 2 invisible. Colour was the best-scored asset (2.12 out of 3) and the least useful, since everyone's good at it. Human identity averaged 0.73 and sound 0.08: the assets that build recognition fastest are the ones nobody touches.
- **Mascots:** 105 mascots, 68 of them commercial. Rare: roughly 1 in several hundred SaaS companies. 61% are animals. More than half live in developer tools and open source.
- **Translation:** the average company keeps 59% of its brand across a border. Voice goes first. US companies (20 of them) kept the least, at 50%.

**The limits I'd say out loud:**
- **Distinctiveness:** the 4 bands (ownable to invisible) were set after the rubric was locked, and Wiz sits right on the cut-off and over the staff cap. The spread (80% generic or invisible) is the finding, more than the single winner. Category differences are too small to be significant.
- **Translation:** a planned comparison of translation tools couldn't run. 90 of 100 companies came back "unknown", and the rule set in advance needed at least 15 per group. Judge agreement was only fair (Step 9).
- **Mascots:** the expensive scrapers scanned about 1,000 candidates and added 8 mascots. Model memory found 87, and one community post found another 8.

### Step 13. Put the draft through a critique panel

**Do this:**
- Before you edit it yourself, give the draft to several reviewers with one job each.
- Then get red-pen notes from models made by other companies.
- Then rewrite it yourself, in your voice.

**Why:** one reviewer only sees one kind of problem.

**No code:** open 5 chats, give each one job (facts, structure, hook, ending, and "argue against my main claim"), then merge the notes.

**In the mascot study:**
- A **10-agent panel**, one job each: voice, consistency with the first study, a contrarian take, fact-checking, structure, the hook, the ending, framework accuracy, the title, and a cold reader. The consistency agent caught a "dead last" claim the first study's data didn't support.
- Two rounds of notes from outside models (Gemini 2.5 Pro, GPT-4o, and Llama 3.3). Gemini suggested a "mascot graveyard", which became the Clippy section.
- A deep research run on the science of mascots: 25 claims tested, 22 confirmed, and 3 killed.
- My own rewrite in Google Docs, from 3,600 words to 2,900.

**In the translation study:** section-by-section review against my written voice guide, then I signed off each section.

### Step 14. Publish the method and disclose your interests

**Do this:**
- Publish the rubric, with its version and date.
- Name the models and the date range of the run.
- List every rule you changed after seeing data.
- Disclose who paid and what you sell.

**Why:** "you can check my work" is the strongest answer to "why should I believe you?"

**In the studies:**
- **Sponsored studies:** say who paid, what they saw before publication, and whether they had any say over the findings.
- **All three:** I sell brand and positioning work, and I set out to show B2B brands are beige. Say that kind of thing up front.

### Step 15. Ship it in pieces and point at the next study

**Do this:**
- Plan the formats before you write: full report, a carousel of the best chart, a newsletter, and a community post.
- End with the question the next study will answer.

**Why:** most people meet a study through one chart. And a series compounds.

**In the studies:** the distinctiveness study became a report, a carousel, and a guest post in Exit Five. Its emptiest asset became the mascot census. The translation study went live on stfo.io on 16 October. Newsletters and LinkedIn posts followed.

---

## Prompts to copy

Four prompts (draft the long list, score one company, argue the score down, and a critique panel) are in [`prompts/`](prompts/).

## Time and cost from the real runs

| | Distinctiveness | Mascots | Translation |
|---|---|---|---|
| **Machine time** | About 5 to 7 minutes per company, 4 at a time | - | 7 waves of about 15 companies over 2 weeks |
| **Data cost** | Estimated $50 to $90 for 100 companies | - | - |
| **Calendar** | First pilot 28 May, rubric locked 5 June | Model recall 18 June, second draft 17 July, data frozen 13 August | Design locked 23 August, live 16 October |
| **Funding** | Self-funded | Self-funded | Sponsored |

A dash means it wasn't recorded.

## What AI was good at, and what it wasn't

| Job | Verdict | Evidence |
|---|---|---|
| Drafting a long list of companies | Good, if checked | About 230 candidates, then screened by code |
| Collecting pages and screenshots | Code was good | Same output every run, cheap |
| Narrow scoring with a fixed format | Good, with a quote check | One scoring call per company in the translation study |
| Catching its own mistakes | Only with a second model | The judge overturned 25% of scores, mostly downward |
| Agreeing with another model | Only fair | 64% agreement between scorer and judge |
| Finding things nobody has listed | Weak | Scrapers added 8 mascots from about 1,000 candidates; one community post added 8 |
| Noticing a script is wrong about reality | Didn't happen | A human opening 8 websites caught the facade error |
| Deciding what the finding means | Never handed over | |

## What broke

| What broke | Study | Fix |
|---|---|---|
| The "blind" judge could see the scorer's hints | Translation | A test that fails if any 6-word phrase leaks |
| A bug manufactured "voice dies first" in the rehearsal | Translation | Caught in code review before launch |
| A script misjudged which sites were facades | Translation | Opening them by hand, then rebuilding the check |
| Japanese text corrupted in the first 3 waves | Translation | Fixed from wave 4, earlier rows disclosed |
| A code review showed 8 parallel workers would lose 34 of 40 progress updates | Translation | A file lock, so one worker writes at a time |
| LinkedIn returned 481 ads for "Linear", every one from LinearB | Distinctiveness | Search by company ID, plus a name check |
| A logged-in browser shared by parallel runs | Distinctiveness | A lock first, then every step rebuilt to run without a browser |
| 60 of 112 mascot images were wrong or dead (one pulled Disney's Encanto) | Mascots | A vision check on every image, then 4 rounds of re-fetching |
| Model recall listed the same mascot 6 times | Mascots | Removing duplicates by company and character |
| Mascot counts drifted between files | Mascots | One master spreadsheet and one rebuild command |

## Starter kit

This repo has every piece:

- `study/predictions.md`: what you expect, dated, before the run.
- `study/definitions.md`: what counts, what doesn't, and the edge cases.
- `study/rubric.md`: the scale, one sentence per score, one example per score, a version number.
- `study/sample.csv`: one row per company.
- `data/<company>/`: one folder per company, with dated pages, screenshots, and scores.
- `study/changes-log.md`: every change, with a date and a reason.
- `scripts/report.py`: the rebuild step. It turns the final scores into every number in the summary.

**The smallest version you can run in two weeks:** 20 companies, one rubric with 3 or 4 dimensions, screenshots by hand, Prompt B in a fresh chat per company, Prompt C in a model from another company, and you on the close calls. Ask a colleague to score 5 of them blind, and publish how often you agreed.
