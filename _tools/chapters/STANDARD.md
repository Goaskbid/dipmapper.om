# DipMapper chapter standard (the "Baedeker of water")

Every page gets one hand-written chapter in `_tools/chapters/<page-file-name>.html` (same name as the page, e.g. `town-nice.html`; a page in a folder uses `__` for the slash, e.g. `swim__berlin.html` for swim/berlin.html, `fish__wahoo.html`, `curated__spain.html`).
`python3 _tools/chapters.py .` puts it into the page (Overview tab, between `<!--dm-chapter-->` markers). The nightly refresh does the same.

## What a chapter is
- 900–1,400 words of original, well-written English prose about THIS place and its water – what makes it special, how it works
  (coast, currents, reefs, lake, river), where to swim / dive / paddle / sail, wildlife and seasons, local rules, safety,
  when to come, how to spend a day, practical tips. Like a Baedeker or a very good magazine travel piece.
- Structure: `<h2>` title, `<p class="chLead">` lead paragraph, 5–7 `<h3>` sections with `<p>` (and at most one short `<ul>`),
  closing `<p class="chSrc">Background: …</p>` naming the real sources used.
- Every fact is checked with a web search before it is written (dates, numbers, names, rules, distances). If a fact cannot be
  verified, leave it out. No invented operators, prices, opening hours or quotes. No reviews, no testimonials.
- Human, varied, concrete. Never write about AI, never mention DipMapper's data machinery, no marketing fluff, no clichés
  ("hidden gem", "nestled", "paradise", "breathtaking"). No links to goaskbid.com, parleymap.com, ticketfomo.com, starppl.com,
  captainleague.ch or solce.ch. Contact address, if ever needed: info@dipmapper.com only.
- Legal caution: rules are stated with their authority ("the Swiss inland navigation ordinance", "the national park authority");
  where rules differ locally, say so.

## Order (QUEUE.md)
Work top-down through QUEUE.md; mark each finished page with [x]. Ten chapters per run, each checked, then release.

## Hubs and activities (24.9.78)
Activity hubs (Things to do, the live map, sailing, kite, surf, diving, fishing, sea life, places) get a chapter that reads like
the opening of a good guidebook section: what the activity is like around the world, the great regions and seasons, how to
choose a place, what to know before you go and how the page helps. City swim pages (swim/<city>) get the story of swimming in
that city: its lake, river or sea, the historic baths, the swimming culture, water quality and the season – checked like every
other chapter.
