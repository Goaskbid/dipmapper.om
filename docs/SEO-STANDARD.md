# DipMapper SEO standard

Applies to every page and every release. Enforced by `_tools/site_gate.py` (see `docs/ANTI-REGRESSION.md`).

## URLs
- One stable URL per thing. Experience guides: `/pick-<id>`; map record pages: `/p/pick-<id>` (noindex, never duplicated at the root). Towns `/town-<id>`, fishing waters `/waters/<id>`, fish `/fish/<id>`, species `/wildlife-species-<id>`.
- Old addresses of moved pages are forwarded by `404.html` (GitHub Pages has no server redirects); internal links always point to the final URL.
- Application states (`/spots?lat=…`, `/?act=…`, `/explore?…`, `/nature-explorer?…`) never get their own canonical and never enter the sitemap; the canonical is the clean page URL.

## Every indexable page
- Absolute, self-referencing canonical on https://dipmapper.com.
- Unique title (≤ 70 characters) and unique meta description (50–170 characters) written from the page's own content – no template sentences that fit any page.
- Exactly one H1; primary content rendered in the HTML, not only by JavaScript.
- `lang="en"` on `<html>`; every image has an `alt` attribute.
- Structured data only where it describes the visible page (WebSite and Organization on the home page, BreadcrumbList, Article, FAQPage, TouristAttraction/Beach/Place, Dataset on /facts). JSON-LD must parse.
- Linked from at least one other page.

## Sitemap and robots
- `sitemap.xml` is generated after every deployment by `_tools/sitemap.py`: only canonical, indexable pages; lastmod changes only when visible content changes.
- `robots.txt` references the sitemap, allows search engines everywhere public, never blocks CSS or JS, blocks AI training crawlers (text and data mining reserved) and the internal folders `/_tools/`, `/docs/`.
- Do not promise AI-search crawler access on the site unless it is configured and checked.

## Content
- Counts come from `counts.json`; different measures (catalogue experiences, guide pages, record pages, towns, fishing waters, waters with official rules, licence countries …) keep their own names.
- No invented facts. Where a source gives no value, say so.
- Comparison pages: current sources with check date, untested features marked "Not verified", no claims of superiority or parity without evidence.
- `/facts` is the factual reference: what the product does, coverage with definitions, sources, methodology and its version, last meaningful update, how to cite.
