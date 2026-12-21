# Handoff: drftadvisory.com industry pages (December 21, 2026)

## What changed today (all live on drftadvisory.com)

1. **One page per industry, off the root.** Each of the 16 tracker industries now has a single page at `drftadvisory.com/<industry>/` (for example `/fire-life-safety/`, `/hvac/`, `/pest-control/`). The `/industries/` hub stays as the index.
   - Retired duplicate pages: all of `/home-services/*`, `/commercial-services/*`, `/industrials/`, `/building-products/distribution/`, `/building-products/manufacturing/`, `/specialty-distribution/foodservice/`. The residential and commercial splits for fire safety and pest control are gone.
   - Every old address 301s to the new page (`RETIRED` in `build.py`, written to `_redirects`). Old `/industries/<slug>/` addresses also 301. Links across the site are rewritten in `fix_links()`.
   - Narrower segment pages were kept (lumber, roofing, interior, millwork, outdoor living, the 20 building products manufacturing segments, MRO, electrical supply). They are linked from their industry page under "Segments we cover."
   - The "Ranking 10 Fire Safety Companies" video moved to `/fire-life-safety/` (`videos.py`).
2. **What Buyers Pay For.** All 16 pages now have this section (`CORE` in `build.py`). The 11 that lacked it got six cards; text for HVAC, pest, garage door and foodservice came from the retired pages.
3. **End-Market Mix card** on all 16 pages. Chris wants this neutral: buyers look at the mix and what it means for business performance. Never say buyers prefer or devalue a mix (commercial, residential, project, new construction).
4. **Industry Outlook section** on all 16 pages (`outlook.py`): a third-party outlook for the next year or two (trade groups or public company guidance), then "Tailwinds We Are Watching" and "Headwinds We Are Watching," then dated source links. Sources include FMI (via the DRFT market outlook post in drft-deal-pages), DRFT's Fall 2026 residential outlook post, ARA, AIA, Harvard JCHS LIRA, NAHB, NRA, ACT Research, APi Group, Lennox, Bosch, Rollins, Ferguson, BrightView, ABM, Republic Services and Pool Corp.
5. Deal counts refreshed from the tracker (719 deals as of December 19, 2026).

## How to rebuild

`python3 build.py ../drft-deal-pages YYYY-MM-DD` with a clone of cmahder/drft-deal-pages next to this repo. Do not run `git checkout -- .` after a build without committing `build.py` edits first; it reverts them.

## Open items

- **Operational benchmarking** (Chris's idea): per-industry benchmarks an owner can compare against, such as revenue per tech, gross margin and recurring revenue share, ideally tied to the Exit Readiness scorecard. Needs credible third-party sources per industry (trade group surveys). Not started.
- **Outlook refresh:** `outlook.py` figures are dated. Update when ARA (quarterly), AIA (January and July), JCHS LIRA (quarterly), NRA (February) and company guidance (Q4 calls in February) publish.
- **Privacy page:** still waiting on attorney review of the text.
- `/building-products/` hub page still exists alongside `/industries/#building-products`; consider folding it in.
- `/exit-readiness-scorecard` redirect is a 302; Chris is fine leaving it.
- Style rules for all DRFT copy: no em dashes, straight quotes only, "Adj. EBITDA", "$Bn"/"$mm".
