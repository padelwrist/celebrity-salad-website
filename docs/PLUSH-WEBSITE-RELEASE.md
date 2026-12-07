# Plush website release

Original artwork and Inter font are copied from app release/1.1-final-polish at 13dd4c042a2ae9cf616c9f01ef6530496feadae8. Blob hashes match the originals; the font licence is included. The original canonical URLs, consent-gated analytics and guide content are preserved.

## Release gates
- Run Website QA and review 105 page/viewport combinations, screenshots, accessibility findings, mobile navigation and consent. Fix issues before production merge, per AGENTS.md.
- Optimise source artwork and font for web delivery (responsive WebP/AVIF, WOFF2, intrinsic sizes) before claiming performance targets. No browser or performance score is claimed yet.
- Once merged, Cloudflare production must be verified before the IndexNow workflow submits updated URLs. Confirm the workflow HTTP response.
- Free Google Search Console: submit https://celebrity-salad.com/sitemap.xml under the verified property; request indexing for the homepage and priority pages. Bing Webmaster Tools: confirm sitemap and IndexNow receipt. No paid SEO plugin required. No claim of Google submission without authenticated access.
- Sitemap and robots.txt remain crawlable. llms.txt is supplementary, not a promise of inclusion in any AI search result.

## First browser QA and remediation (7 December 2026)
Run 47870761419: static canonical and sitemap validation passed; browser execution completed 105 combinations, 88 required attention (80 navigation colour-contrast, 7 compact scrollable tables, 1 test locator timeout caused by the changing accessible menu label). Screenshot inspection also identified the legacy coral navigation surface, stacked desktop round cards, and black image rectangles caused by isolated blending. The follow-up commit addresses these issues and adds stable menu assertions on every compact page, a desktop round-grid regression and actionable CI failure logging. Verification is pending the subsequent QA run; do not treat remediation as a pass until the results are available.

## Second browser QA
Run 47872312556: 81 combinations still failed: 80 due to the inherited `.js .topbar header .site-nav` coral rule outside its intended media query and one due to a legacy comparison table. The next revision explicitly overrides the original selector at all widths, covers every scrollable table, checks unobscured mobile menu links, and asserts Inter is loaded. The asset generation script retains original artwork and produces compressed web derivatives.

The asset preparation workflow writes only to the named review branch and exports the exact source for independent verification. It does not deploy production. The normal QA workflow remains read-only. Remove the temporary preparation workflow before merging.

## Release acceptance
GitHub Actions Website QA run 47874762907 completed successfully: 105 canonical page/viewport combinations, zero flagged failures, including axe-core, mobile menus, round grid, image integrity and Inter loading. Asset preparation run 47874743175 published the WebP and WOFF2 files and passed static validation. Original assets total 7,832,471 bytes; committed web derivatives total 1,207,124 bytes (84.6% reduction). The temporary branch-only asset publishing workflow is removed. Subsequent QA uses the committed derivatives directly. Original brand artwork is preserved. Production and indexing receipt are tracked separately.
