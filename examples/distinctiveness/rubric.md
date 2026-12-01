# Example rubric: State of B2B Brand Distinctiveness

**Version:** 0.3
**Date locked:** 2026-06-05
**Based on:** Jenni Romaniuk, *Building Distinctive Brand Assets*
**Study type:** score a sample
**Sample:** 100 B2B tech companies

This is the real rubric behind the study, cleaned up for reuse. It scores 8 brand assets from 0 to 3, so the maximum is 24.

## Scale

| Score | Meaning |
|---|---|
| **0** | Absent, or a pure system default (no defined type stack, no brand colour) |
| **1** | Present, but the category default (the Inter font, generic blue, an "AI-powered platform" tagline) |
| **2** | Present on 3 or more surfaces. Consistent and stable for the shorter of 2 years or half the company's age |
| **3** | All of 2, plus clearly different from a named comparison set (the benchmark grid) |

**Why "half the company's age":** a company founded in 2024 can't have been stable for 2 years. A 2022 company needs about 2 years; a 2024 company needs about 12 months.

**Benchmark grid:** before scoring any category, put 5 to 8 competitors side by side (logos, colours, hero copy, fonts, product screenshots, and graphic devices). Every 3 must be checked against that grid. No calling anything "distinct" from memory.

## The 8 assets

### 1. Logo

**ID:** logo
**Scale:** shared

**Look at:** the mark, the wordmark, lockups, the favicon, the current site, the site 2 years ago (Wayback Machine), and the brand guidelines page if there is one.
**Also check:** whether ads and videos use the logo the same way as the site.
**Score 3 examples:** Linear, Vercel, Figma.

### 2. Distinctive visual device

**ID:** visual_device

A recurring graphic shape or motif that shows up on 3 or more surfaces, apart from the logo. Stripe's gradient mesh and Linear's dot grid are good examples.

| Score | Definition | Example |
|---|---|---|
| 0 | No recurring device beyond the logo | No device found |
| 1 | A generic device shared with 10 or more category peers (gradient blob, noise texture) | A gradient hero, common in developer tools |
| 2 | A specific device. Consistent on 3 or more surfaces and stable over time | Linear's dot grid |
| 3 | All of 2, plus clearly distinct from the benchmark grid | Stripe's gradient mesh |

**Edge cases:**

| Situation | Ruling |
|---|---|
| Just the logo, abstracted | Score 0 here. It belongs to the logo |
| A shape taken from the logo and used on its own (frames, backgrounds, containers) on 3 or more surfaces | Counts. Score it on the ladder |
| Only appears inside the product | Score 0 here. It belongs to asset 8 |
| Appears in marketing and in the product | Score both assets separately |

**Who scores:** a model can find candidates and count surfaces. A human makes the final call.

### 3. Taglines and phrases

**ID:** taglines
**Scale:** shared

**Look at:** the site hero (now and 2 years ago), footer, meta description, about page, social bios, ad copy, and any named method or manifesto page.
**Score 3 examples (as captured in June 2026):** Linear (its manifesto, the Linear Method, and a strict naming style), Figma ("Where teams design together"), Stripe ("Payments infrastructure for the internet").

### 4. Recurring human identity

**ID:** human_identity
**Scale:** shared

Three types. Score the strongest one present.

- **Mascot:** a brand character.
- **Founder:** one founder as the face of the brand.
- **Collective:** a named team with a recognisable craft identity (for example a public design lead plus a named team page).

**Also check:** whether videos use a recurring presenter or voice.

### 5. Sound

**ID:** sound
**Scale:** shared

**Always scored by a human, by ear.** Listen to 4 videos: the newest, one 6 to 12 months old, the oldest available, and one customer story.

Checklist: a recurring intro sound, a consistent music style, a consistent voiceover voice, and music that's distinct from generic software-trailer music.

0 is common in B2B. Don't over-invest in scoring 0s.

### 6. Colour

**ID:** colour
**Scale:** shared

**Look at:** the colours the site actually uses, the same site 2 years ago, and the brand guidelines.
**Score 3 needs:** named colours in the guidelines, 2 years of stability, and a palette that isn't the category default.
**Also check:** whether ad colours match site colours. A mismatch rules out a 3.

### 7. Typography

**ID:** typography

| Score | Type choice |
|---|---|
| 0 | No defined type, system fonts only |
| 1 | A category-default typeface used consistently (Inter, Helvetica Now) |
| 2 | An uncommon off-the-shelf typeface used consistently (GT America, ABC Diatype, Tobias) |
| 3 | A custom or owned typeface (Vercel's Geist) |

**Inter scores 1.** Most modern B2B software sits there.

### 8. Signature product motif

**ID:** product_motif
**Scale:** shared

**Look at:** product screenshots on the marketing site, the product itself, and the site's history.
**Score 3 test:** would someone in the category recognise this piece of the interface out of context? Linear's status circles, Notion's icon system, and Figma's multiplayer cursors pass.

## Evidence surfaces (not scored)

Paid ads and owned video were scored assets in version 0.2. The pilot showed they're places where assets appear, so in 0.3 they're evidence for the other assets. If a brand uses its assets inconsistently in ads compared with its site, that rules out a 3 on the asset concerned.

## Threshold

A company **passes** ("has built a distinctive brand") when all four are true:

1. 4 or more assets score 2 or higher.
2. 2 or more assets score 3.
3. At least 1 verbal asset (taglines or naming) scores 2 or higher.
4. At least 1 visual asset (logo, visual device, colour, typography, or product motif) scores 2 or higher.

## Data rules

- **n/a is not 0.** If a surface can't be checked (a login wall, a dead page), mark it n/a and leave it out of the threshold count.
- **Pending is explicit.** If an asset is started but not finished, mark it pending. Don't guess.

## Prediction made with this rubric

Written before the full run: 5 to 12% of companies would pass the threshold. **9 of 100 did.**

## What changed between versions

- **0.1 to 0.2 (after the Linear pilot):** the Inter font scores 1, stability scales with company age, and a benchmark grid is required for every 3.
- **0.2 to 0.3 (a redesign a week later):** paid ads and video became evidence, and the distinctive visual device was added as asset 2.
