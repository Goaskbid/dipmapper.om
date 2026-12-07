# Anti-regression suite and release gate

A release zip is built only when all mandatory checks pass. Every defect found by an audit gets a check here in the same release.

## Static gate – `_tools/site_gate.py <site-root>` (mandatory, exit code 1 on any FAIL)
| # | Requirement | Check |
|---|---|---|
| 1 | Production build succeeds | build script exits 0; gate runs on its output |
| 2 | Known URL patterns | one URL per pick (root guide or /p/ record, never both); moved URLs listed in 404.html |
| 3 | HTTP status (static) | every internal link resolves to a file (GitHub Pages serves files 1:1) |
| 4 | Internal link validity | no broken internal links, no links to moved pages, no `/beach-towns`-style ghosts |
| 5 | Canonical correctness | every indexable page has an absolute self-canonical; app pages canonicalise to the clean URL |
| 6 | Robots directives | robots.txt references the sitemap, blocks no search engine site-wide, never blocks CSS/JS |
| 7 | Sitemap consistency | every indexable page is in the sitemap, no noindex/redirect/parameter URL in it |
| 8 | Metadata uniqueness | titles and descriptions present and unique across indexable pages |
| 9 | H1 and main content | exactly one H1 per indexable page |
| 10 | Server-rendered content | indexable pages carry real text in the HTML |
| 11 | Structured data | every JSON-LD block parses and has @context |
| 12 | Public counts | every count phrase matches `counts.json` |
| 13 | Template variables | no visible undefined / NaN / null / `{{ }}` / "at ." |
| 14 | Placeholders | no `href="#"` or empty links, no TODO / lorem ipsum |
| 15 | Developer exposure | no localhost, test lab, debug or relay text, no internal identifiers, no build labels |
| 16 | Duplicate URLs / content | no identical main content on two indexable pages |
| 17 | Image and asset integrity | every referenced image, script and stylesheet exists; every image has alt |
| 20 | Performance | HTML of an indexable page under 900 KB (warning above 500 KB) |

## Browser suites (mandatory before every release)
| # | Requirement | Suite |
|---|---|---|
| 18 | Mobile layout | no sideways scrolling on any page at 320 and 390 px (t85hs) |
| 19 | Application functionality | map, search, filters, tabs, fishing, towns, places, saved items (t83, t83b, t84, t85), six visitor questions (t39), feature checks per release |

## After deployment
- `git pull` the production repository, check `version.txt`, run the gate on it.
- The sitemap workflow runs the gate after every deployment; a red run means a production check failed – repair or roll back.

## Defects that became checks
| Date | Defect | Check |
|---|---|---|
| 2026-12-07 | Fact-file boxes empty on 440 places (live lookup only) | static fact rows in every box; empty live boxes hide |
| 2026-12-07 | Counts that disagreed (fishing rules 41 vs 40 tables, species 45 vs 65, water countries 41 vs 36, experiences "100 countries" vs 102) | registry + check 12 |
| 2026-12-07 | Links to pick pages that do not exist or only exist under /p/ | check 4 |
| 2026-12-07 | "Official" labels on links that were never verified | link-check status or public-authority domain required |
| 2026-12-07 | Template meta descriptions on picks and waters | check 8 plus generator change |
