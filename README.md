# drft-site

Preview build of the redesigned DRFT Advisory site, for preview.drftadvisory.com.

- Plain static HTML, CSS and JS. No build step: Netlify publishes the repo root (see `netlify.toml`).
- `index.html` is the home page. Shared styles are in `assets/css/site.css`.
- The buyer lookup figures are in `assets/js/lookup.js` (from the DRFT Deal Tracker, updated December 14, 2026).
- Search engines are blocked while this is a preview (`robots.txt`, the `noindex` meta tag, and the header in `netlify.toml`). Remove all three at launch.
- The yard photo and headshot load from the current drftadvisory.com site. Replace them with files in `assets/img/` before the Airo site is retired.
- Menu links that have no page here yet point to the current live pages.
