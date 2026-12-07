# AGENTS.md – standing rules for every change to DipMapper (dipmapper.com)

Read this file, `docs/SEO-STANDARD.md` and `docs/ANTI-REGRESSION.md` before any work on this repository. These rules are permanent. They may only be weakened or removed with the owner's explicit written approval.

## Deployment
- Production: https://dipmapper.com, served by GitHub Pages from this repository (`main`).
- A release is one zip `deploy-*.zip` uploaded on the repository's upload page; `.github/workflows/deploy.yml` unpacks it. Every zip stays under 25 MB.
- Never push or commit to this repository from an agent session; the owner uploads the zip.

## Release gate (mandatory)
1. Build the site, then run `python3 _tools/sitemap.py <site>` and `python3 _tools/site_gate.py <site>` on the simulated deployment (the live repository with the zip applied).
2. If the gate reports any FAIL, the zip must not be built or handed over. Fix the cause in the generator, template, data or registry – never on a single page.
3. Run the browser suites (mobile layout, application functionality, the visitor-question tests).
4. Add a dated entry to `docs/CHANGELOG.md`.
5. After the owner uploads: check the deployed repository (`git pull`) with the same gate and confirm the version is live. A local build is never proof of production.
The gate also runs in GitHub Actions after every deployment (inside the sitemap job); a red sitemap job means a production check failed.

## Source of truth
- Every public count comes from `counts.json` (built from the data at release time, each count with its definition). Never type a count into a template. A new kind of count needs a registry entry and a claim pattern.
- "Official" is used only for public-authority links or links that passed the last link check.
- Authorship: DipMapper is made by its founder, Torsten Sauter. Do not invent staff, editors, credentials or addresses.

## Never expose
Development panels, test interfaces, internal settings, debug output, placeholder links (`#`), unresolved variables, internal source identifiers, stale build labels, contradictory counts, broken images, misleading claims, empty generated pages.

## Every defect becomes a test
When an audit finds a defect, add a check to `_tools/site_gate.py` (or a browser test) in the same release.

## No comparisons
DipMapper shows its own features. No pages or sections that compare DipMapper with other apps or websites, and no competitor names in the content. The release gate fails on both.
