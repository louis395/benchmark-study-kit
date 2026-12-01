# Example definitions: B2B Mascot Census

**Study type:** count a whole market
**Question:** how many B2B tech brands run a real mascot?
**Result:** 105 mascots (68 commercial, 37 open-source)

This is how the census decided what counted. Counting studies live or die on this page.

## The thing we're counting

A recurring character that a B2B tech brand or project uses as part of its identity.

## Counts

- An animal, creature, robot, or person drawn as a character and used across the brand (GitHub's Octocat, the Go Gopher, Mailchimp's Freddie).
- A logo mark that has been named and used as a character in its own right (GitLab's tanuki). These count, though most are a face more than a fully developed character.
- A character that only appears on a few surfaces, as long as it recurs. Each one is tagged by how central it is: core, secondary, or minor.

## Doesn't count

- A logo mark that's never used as a character.
- A founder's face, or any real person acting as the face of the brand.
- Characters made by agencies or illustration studios for their own promotion.
- Mascots of consumer brands, or brands that don't sell to businesses.
- One-off illustrations that never come back.

## Edge cases

| Situation | Ruling |
|---|---|
| Open-source project mascots (a programming language, a framework) | Counted, but tagged **open-source** and reported separately. They answer to a community, not to a sales team, so lumping them in would flatter B2B marketing |
| The same character listed under several project names | Count it once per company and character |
| A character only found on a 404 page or in a footer | Counts if it's a real recurring character |
| Unsure after checking a screenshot | Doesn't count. When unsure, say no |

## Tags recorded for every mascot

- **Commercial or open-source**
- **Character type:** animal, invented creature, robot (or AI persona), human, object, or other
- **Category:** for example developer tools, security, martech, fintech, or data
- **Prominence:** core, secondary, or minor
- **How it was found:** model recall, scrapers, site scan, community, or manual

## How the count was built

Each pass covered a blind spot of the one before:

1. **Model recall:** ask a model to name every B2B mascot. Finds the famous ones, with lots of duplicates.
2. **Scrapers:** Product Hunt launches, image search in several languages, and startup directories.
3. **Site scan:** crawl several pages per site, including the 404 page, looking for character names and illustration styles.
4. **Blind-spot pass:** swag and sticker pages, "meet our mascot" pages, and screenshots of sites whose images carry no descriptions.
5. **Community:** ask a community of B2B marketers.
6. **Human review:** one card per candidate. Keep it or cut it, using this page.

**What each pass found, in the end:** model recall 87, automated searching 8 (from about 1,000 candidates), and one community post 8. Two more came from the author's own knowledge.

## The denominator

The census reported 68 commercial mascots against an outside estimate of about 30,000 SaaS companies, or roughly 1 in 441. Treat the count as a floor (every new pass found more) and the 30,000 as an estimate. "Rare" is the safe claim.
