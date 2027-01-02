Release regression check (since v25.1.2) – run for every release against the live main branch:
1. structure_check.py <main-checkout> <release-checkout>: every page compared; any page that loses its h1, menu, breadcrumbs,
   ontology block, chapter, sections, cards, FAQ, canonical or description, or more than 10% of its text, is listed.
2. browser_check.py: 20 key pages, phone and desktop, old vs new: JS errors, horizontal scroll, menu, back-to-top, start at top.
3. consent_network_check.py: ad requests measured for no decision / reject / accept / withdraw / consent-banner failure.
A release ships only with 0 findings in all three.
