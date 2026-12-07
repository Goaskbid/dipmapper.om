# Changelog – dipmapper.com

## 23.98.0 – 2026-12-07
- `/alternatives` removed: DipMapper shows its own features only, no comparisons with other apps (owner rule). The file is deleted via `_delete.txt`.
- New Places page `/lake-and-river-swimming`: 49 lake baths, river swims, lidos and mountain lakes in and around the Alps, with map, regions, search and safety notes; linked from the Places switcher and the swimming pages.
- Card photos: when Commons has no picture for the name, a free photo taken within 10 km of the place is used (islands and lakes).
- Experience cards: repeated boilerplate (generic price, contact, route and planning lines) said once per page instead of on every card; the heaviest page drops below the weight limit.

## 23.97.0 – 2026-12-07
- One registry for every public count (`counts.json`, definitions on `/facts`); corrected: waters with official rules 40 (was 41), species guides 65 (was 45), countries with fishing waters 36 (was 41), countries in the experience catalogue 102 (was "100"), fish profiles 98 named consistently.
- Pick URLs: one URL per pick; links to the 17 pick pages that never existed turned into plain text; links to moved records point to /p/ directly; all 203 old record addresses forwarded.
- "Official" labels only for public authorities and links that passed the link check; dead links removed; social pages named as such.
- Page-specific meta descriptions for experience guides and fishing waters; generic aquarium filler rewritten.
- Truthful authorship ("DipMapper", no invented editorial team).
- New `/facts` (key facts and methodology, Dataset markup) and `/alternatives` (comparison with check date, untested features marked).
- Release gate `_tools/site_gate.py`, repository rules `AGENTS.md`, `docs/SEO-STANDARD.md`, `docs/ANTI-REGRESSION.md`; the gate runs before every release and after every deployment.

## 23.96.0 – 2026-12-07
- Map icons and names, distinct colours, "Play the year" story, faster nature explorer (one request per place), water-edge design, anchor colour per tab, press kit.

## 23.95.0 – 2026-12-07
- Fact files filled with DipMapper figures; maps open Places, Sea life, Diving and Fishing; solunar times, catch log, islands guide, what-to-order and beach-bar guides; section tabs harmonised.
