# RUN CONTROL – read this first (27 Dec 2026, 18:10)
Too many runs were scheduled at once and blocked Anton's account. Until this section is changed:
- Card-text runs: ONLY "slice 0" and "slice 4" work (Anton, 18:41: "4 runs"). Every other card-text slice stops at once: no edits, no commit, no message.
  Both ignore their modulo filter: slice 0 takes the first 30 open "- [ ]" lines with an even index in ITEMS.md, slice 4 the first 30 with an odd index.
- Chapter runs: ONLY "slice 0" and "slice 1" work. Every other chapter slice stops at once: no edits, no commit, no message.
  Slice 0 takes the open lines with an even index, slice 1 those with an odd index (instead of modulo 8).
- Quality before speed: the goal is an excellent water Baedeker. Write fewer texts rather than weaker ones.
- 25.2.1 (Anton, 2 Jan 2027: "we need many more ranked experiences – and all need Baedeker and ontology"): every chapter run
  (slice 0 and slice 1) ALSO adds 2 new ranked water experiences, after its chapters. Rules:
  · one file per experience: `_tools/chapters/experiences/<id>.json` (id: lower-case words joined by "-", starting with the activity,
    e.g. `dive-tulamben-liberty`); the nightly refresh merges it into picks.json (Things to do, rankings, the map) – never edit picks.json.
  · fields: {"id","n" (name),"a" (activity, one of the activities already used in picks.json),"c" (country in English),"cc" (ISO code),
    "la","lo" (checked coordinates, 4 decimals),"ar" (area or town),"w" (120–220 words, Baedeker voice: what it is, why it is special,
    what you see, when and how),"se" (season in words, e.g. "May to October" or "All year"),"m" (list of month numbers in season),
    "u" (the operator's or authority's own https page, checked),"s" (score 40–95: how notable worldwide),"src" (list of the https sources used)}
  · only real, verifiable places and operators, each fact checked with a web search; no prices, no opening hours, no quotes, no reviews.
  · not already in picks.json (search it for the name and for places within 2 km first); spread over the world – no country twice in one run,
    and prefer regions with few experiences so far.
  · the Baedeker chapter for the new experience goes into QUEUE.md as an open line `- [ ] pick-<id>` for a later run.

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

## Card texts (25.0.2)
Every card of the curated directory (each bathing place, island, waterfall, restaurant, dive site, event …) gets its own
description in `_tools/chapters/items/<osm-id>.html`; `_tools/item_texts.py` (run by chapters.py) puts it into the card.
- 180–400 words, one `<h3>` headline of its own (never the bare name, never the same pattern twice in a row – vary the angle:
  a scene, a fact, a season, a person, a sound), then 2–4 `<p>`, then `<p class="chSrc">Background: …</p>`.
- What a Baedeker would tell: what it is and what makes it worth the trip, its story (founding, the people behind it, famous
  guests), what you see, do, eat or drink there, the season and the best hour, how to get there, what it costs if the
  operator publishes it, rules and risks with their authority, and what to pair it with nearby.
- Checked like every chapter; unverifiable facts are left out. Varied, human, concrete; no AI wording, no clichés, no
  testimonials, no invented prices or hours.

## Chapters 25.0 (27 Dec 2026)
Chapters are 2,500–4,000 words with 10–14 sections: history, the water, sights, culture and famous people, events through
the year, food and drinks, getting there and transfers, getting around, safety and risks (with the authority), when to go
month by month, practical matters, a perfect day. Headlines vary from page to page. Existing chapters under 2,500 words are
deepened to this standard.

## Written for readers, Google and AI assistants alike (27 Dec 2026)
Anton: "all of these contents must be written in a way that google and ai and users all love, really love". For every chapter and card text:
- Answer first. The first two sentences say plainly what the place or thing is, where it is and why it is worth going – the lines a search result or an AI answer quotes.
- Headlines people would type or ask, phrased naturally and varied ("When the lake is warm enough", "From the airport to the beach", "What locals eat after a swim") – never the same pattern twice in a row, never keyword-stuffed.
- Exact, checkable detail: full official names (and the local name once), numbers with units, months, distances, dates with "as of <year>" where things change, and the authority behind every rule.
- Short paragraphs of 2–4 sentences, one idea each; at most a few short lists for things readers scan (what to bring, how to get there).
- Real substance in every sentence: no filler, no superlatives without a reason, no "we visited" or invented experience, no copying from the sources – say it in your own words.
- Surprise the reader: in every text at least one detail most guides miss (a story, a person, a local habit, a number) – checked like everything else.
- Link related DipMapper pages that exist in the repository (town guides, swim/<city>, activity pages) with natural anchor text; never invent a URL.
- End with the Background line naming the real sources, so readers and search engines can see where the facts come from.
