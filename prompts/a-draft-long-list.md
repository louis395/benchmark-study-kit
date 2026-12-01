# Prompt A: draft the long list

Use it to build your sample (Playbook, Step 3). Ask for about 3 times as many companies as you need, then check every row yourself against your rules.

```
You're helping me build a sample for a benchmark study.

Rules:
- Category: [category]
- Staff: [for example, 50 to 1,000]
- Regions: [regions]
- Other rules: [for example, at least one second language on the website]

List [3x the number I need] companies that fit. For each, give: name,
website, category, country, founding year, approximate staff count, and
how sure you are it fits (high, medium, or low).

Don't include: [your clients, prospects, sponsor's customers].
Don't invent companies. If you're unsure a company exists or fits, mark
it low. I'll check it.

Return a table I can paste into a spreadsheet.
```

**Watch out:** model-drafted lists lean towards famous, English-speaking, easy-to-find companies. Run the prompt in two different models and merge the lists, or add a few rounds with "now list companies that are less well known".
