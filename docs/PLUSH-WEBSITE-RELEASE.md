# Plush website release

Original artwork and Inter font are copied from app release/1.1-final-polish at 13dd4c042a2ae9cf616c9f01ef6530496feadae8. Blob hashes match the originals; the font licence is included. The original canonical URLs, consent-gated analytics and guide content are preserved.

## Release gates
- Run Website QA and review 105 page/viewport combinations, screenshots, accessibility findings, mobile navigation and consent. Fix issues before production merge, per AGENTS.md.
- Optimise source artwork and font for web delivery (responsive WebP/AVIF, WOFF2, intrinsic sizes) before claiming performance targets. No browser or performance score is claimed yet.
- Once merged, Cloudflare production must be verified before the IndexNow workflow submits updated URLs. Confirm the workflow HTTP response.
- Free Google Search Console: submit https://celebrity-salad.com/sitemap.xml under the verified property; request indexing for the homepage and priority pages. Bing Webmaster Tools: confirm sitemap and IndexNow receipt. No paid SEO plugin required. No claim of Google submission without authenticated access.
- Sitemap and robots.txt remain crawlable. llms.txt is supplementary, not a promise of inclusion in any AI search result.
