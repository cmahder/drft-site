import os
"""Build the industry pages for the DRFT Advisory preview site from the deal tracker data.

Usage: python3 build.py <path to drft-deal-pages clone> <as_of YYYY-MM-DD>
Reads the tracker CSVs and write-ups in the drft-deal-pages repo (through its build_site.py helpers)
and writes industries/index.html, industries/<slug>/index.html and thanks/index.html here.
The home page (index.html) is hand-written and is not touched.
"""
import datetime, html, importlib.util, pathlib, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path(sys.argv[1]).resolve()
AS_OF = sys.argv[2]
_argv = sys.argv; sys.argv = ["build_site.py", AS_OF]
spec = importlib.util.spec_from_file_location("deal_pages", SRC / "build_site.py")
dp = importlib.util.module_from_spec(spec); spec.loader.exec_module(dp)
sys.argv = _argv

e = lambda s: html.escape(str(s or ""), quote=True)
TRACKER = "https://deals.drftadvisory.com"
RESOURCES = "https://resources.drftadvisory.com"
MAIN = "https://drftadvisory.com"
BOOK = "https://calendly.com/chris-drftadvisory/drft-intro"  # rewritten by calendly_to_start(), then contact.py adds the live contact buttons
YEAR = dp.AS_OF.year
UPDATED = dp.AS_OF.strftime("%B %-d, %Y")
GROUPS = [
    ("Building Products", ["bp-dist", "bp-mfg"]),
    ("Commercial And Site Services", ["fls", "landscape", "waste", "cleaning", "rental", "diesel"]),
    ("Home And Trade Services", ["hvac", "plumbing", "electrical", "pest", "pool", "garage"]),
    ("Specialty Distribution", ["spec-dist", "food"]),
]
BY_KEY = {i[0]: i for i in dp.INDUSTRIES}
# Sell-side guide page (from the old site) for each tracker industry, and the reverse.
GUIDE = {"fls": "/commercial-services/fire-life-safety", "hvac": "/home-services/hvac-plumbing-electrical", "plumbing": "/home-services/hvac-plumbing-electrical",
         "electrical": "/home-services/hvac-plumbing-electrical", "rental": "/commercial-services/equipment-rental", "diesel": "/commercial-services/fleet-diesel-repair",
         "bp-dist": "/building-products/distribution", "bp-mfg": "/building-products/manufacturing", "spec-dist": "/specialty-distribution",
         "pest": "/home-services/pest-control", "garage": "/home-services/garage-service", "food": "/specialty-distribution/foodservice"}
TRACK_FOR = [("/commercial-services/fire-life-safety", "fls"), ("/home-services/fire-safety", "fls"), ("/home-services/hvac-plumbing-electrical", "hvac"),
             ("/commercial-services/equipment-rental", "rental"), ("/commercial-services/fleet-diesel-repair", "diesel"), ("/building-products/manufacturing", "bp-mfg"),
             ("/building-products", "bp-dist"), ("/specialty-distribution/foodservice", "food"), ("/specialty-distribution", "spec-dist"),
             ("/home-services/pest-control", "pest"), ("/commercial-services/pest-control", "pest"), ("/home-services/garage-service", "garage")]
GROUP_OF = {k: g for g, ks in GROUPS for k in ks}
import contact
import outlook
# One page per industry, at drftadvisory.com/<slug>/. The old guide pages below are no longer built; _redirects sends them to the industry page.
IND_URL = lambda slug: f"/{slug}/"
RETIRED = {"/home-services": "/industries/", "/commercial-services": "/industries/", "/industrials": "/industries/",
           "/home-services/pest-control": "/pest-control/", "/commercial-services/pest-control": "/pest-control/",
           "/home-services/fire-safety": "/fire-life-safety/", "/commercial-services/fire-life-safety": "/fire-life-safety/",
           "/home-services/garage-service": "/garage-door-service/", "/home-services/hvac-plumbing-electrical": "/hvac/",
           "/commercial-services/fleet-diesel-repair": "/diesel-fleet-repair/", "/commercial-services/equipment-rental": "/equipment-rental/",
           "/specialty-distribution/foodservice": "/foodservice-distribution/", "/specialty-distribution": "/specialty-distribution/",
           "/building-products/distribution": "/building-products-distribution/", "/building-products/manufacturing": "/building-products-manufacturing/"}
# Every article lives once, on deals.drftadvisory.com. The old /blog/<slug>/ pages are not built; _redirects sends them there (301).
MOVED_POSTS = {
    "/blog/accel-kkr-point-of-rental-investment": "/equipment-rental/accel-kkr-invests-in-point-of-rental/",
    "/blog/alliant-power-family-machine-denver": "/diesel-fleet-repair/alliant-power-buys-family-machine/",
    "/blog/anticimex-killers-portland-deal-review": "/pest-control/anticimex-fills-west-coast-gap-in-portland/",
    "/blog/ara-equipment-rental-forecast-2026": "/equipment-rental/rental-forecast-rises-but-not-everywhere/",
    "/blog/atlantis-pye-barker-fire-security-deal-review": "/fire-life-safety/two-fire-and-security-deals-two-ways-to-sell/",
    "/blog/axn-growth-partners-northwest-arizona-deal-review": "/pest-control/axn-closes-two-northwest-arizona-deals/",
    "/blog/bldr-investor-day-2026": "/building-products-distribution/bldr-investor-day-same-sales-target-five-years-later/",
    "/blog/brightstar-mhg-trupar-deal-review": "/equipment-rental/mhg-adds-trupar/",
    "/blog/building-products-distribution-ma-landscape": "/building-products-distribution/bp-distribution-ma-landscape/",
    "/blog/carlisle-vision-2030-permatherm-deal-review": "/building-products-manufacturing/carlisle-vision-2030-permatherm/",
    "/blog/class-8-truck-orders-fell-october-2026": "/diesel-fleet-repair/truck-orders-fell-36-percent-october/",
    "/blog/core-main-harrington-deal-review": "/specialty-distribution/core-main-buys-harrington/",
    "/blog/deal-notes-early-december-2026": "/deal-notes/deal-notes-early-december-2026/",
    "/blog/deal-notes-late-november-2026": "/deal-notes/deal-notes-late-november-2026/",
    "/blog/decks-docks-decking-superstore-deal-review": "/building-products-distribution/decks-docks-buys-decking-superstore/",
    "/blog/equipment-rental-monthly-november-2026": "/equipment-rental/equipment-rental-monthly-november-2026/",
    "/blog/event-rental-roll-ups-november-2026": "/equipment-rental/event-rental-roll-ups-november-2026/",
    "/blog/fleet-value-vs-earnings-rental-yard-pricing": "/equipment-rental/fleet-value-vs-earnings/",
    "/blog/guardian-alarm-multiguard-indiana": "/fire-life-safety/guardian-alarm-buys-multiguard/",
    "/blog/home-depot-lowes-q3-2026": "/building-products-distribution/home-depot-lowes-q3-pro-spend-outpaces-homebuilders/",
    "/blog/how-to-sell-a-middle-market-business": "/seller-guides/how-to-sell-a-middle-market-business/",
    "/blog/ibp-old-dominion-group-deal-review": "/building-products-distribution/ibp-biggest-bet-old-dominion-group/",
    "/blog/imperial-brady-mansfield-paper-deal-review": "/specialty-distribution/imperial-brady-to-buy-mansfield-paper/",
    "/blog/linamar-genie-deal-review": "/equipment-rental/linamar-buys-genie/",
    "/blog/opifex-synergy-advantage-permian-deal-review": "/equipment-rental/opifex-synergy-buys-advantage/",
    "/blog/poolcorp-team-horner-deal-review": "/specialty-distribution/poolcorp-buys-team-horner/",
    "/blog/qxo-beacon-deal-review-part-1": "/building-products-distribution/qxo-deal-review-part-1-beacon-only/",
    "/blog/qxo-gms-deal-review-part-2": "/building-products-distribution/qxo-deal-review-part-2-the-gms-deal-that-got-away/",
    "/blog/qxo-kodiak-topbuild-deal-review-part-3": "/building-products-distribution/qxo-deal-review-part-3-kodiak-and-topbuild/",
    "/blog/qxo-legacy-beacon-turns-new-targets-part-4": "/building-products-distribution/qxo-deal-review-part-4-legacy-beacon-and-new-targets/",
    "/blog/residential-construction-outlook-fall-2026": "/market-outlook/residential-construction-outlook-fall-2026/",
    "/blog/rexel-gcg-deal-review": "/specialty-distribution/rexel-closes-gcg/",
    "/blog/rollover-equity-what-partnering-with-a-platform-really-means": "/seller-guides/rollover-equity-what-partnering-with-a-platform-means/",
    "/blog/sciens-firetron-houston-deal-review": "/fire-life-safety/sciens-buys-firetron/",
    "/blog/solitude-bain-capital-deal-review": "/environmental-services/bain-capital-buys-solitude-lake-management/",
    "/blog/storent-60mm-us-rental-expansion": "/equipment-rental/storent-raises-60mm-for-us-rental-yards/",
    "/blog/sunbelt-830mm-specialty-bolt-ons": "/equipment-rental/sunbelt-830mm-specialty-bolt-ons/",
    "/blog/white-cap-american-producers-supply-deal-review": "/building-products-distribution/white-cap-buys-american-producers-supply/",
    "/blog/why-pest-control-companies-transact-at-premium-multiples": "/pest-control/why-pest-control-trades-at-premium-multiples/",
    "/blog/your-techs-are-an-asset-diesel-shop-bench": "/diesel-fleet-repair/techs-are-an-asset/",
    # older addresses of two of the same posts
    "/blog/accel-kkr-point-of-rental": "/equipment-rental/accel-kkr-invests-in-point-of-rental/",
    "/blog/opifex-synergy-advantage-equipment-rental": "/equipment-rental/opifex-synergy-buys-advantage/",
}
# Narrower segment pages linked from each industry page.
SEGMENTS = {"bp-dist": "/building-products/", "bp-mfg": "/building-products/manufacturing/", "spec-dist": "/specialty-distribution/"}
SEG_PAGES = {}


def seg_name(n):
    """Page title cut down to the segment, e.g. "Sell Your Door Manufacturing Company" to "Door"."""
    n = re.sub(r"^Sell Your (Truss or Wall Panel Plant)$", "Trusses & Wall Panels", n)
    n = re.sub(r"^Sell Your | M&A.*$| (Manufacturers|Manufacturing|Products|Materials|Company|Business)\\b(?= M&A|$)", "", n)
    n = re.sub(r" (Manufacturers|Manufacturing|Products|Materials|Distribution Business|Business|Company)$", "", re.sub(r" (Manufacturers|Manufacturing|Products)$", "", n)).strip()
    return {"Door": "Doors", "Door Manufacturing": "Doors", "Window Manufacturing": "Windows", "Window": "Windows", "Cabinet": "Cabinets"}.get(n, n)

STEPS = [("01", "Free Consultation And Valuation", "2&ndash;4 weeks"), ("02", "Preparation And Marketing Materials", "4&ndash;6 weeks"),
         ("03", "Buyer Outreach And Negotiation", "6&ndash;12 weeks"), ("04", "Due Diligence And Close", "About 3 months from signed LOI")]
CAVEATS = {"diesel": "<b>This is a floor, not a ceiling.</b> These are announced deals only. Most diesel and fleet repair shop sales are small, private and never announced, so the real number is likely much higher."}


def HEADER(active):
    return f"""<header class="site-header light">
  <div class="wrap">
    <a href="/" aria-label="DRFT Advisory home"><img src="/assets/img/drft-logo.png" alt="DRFT Advisory" width="218" height="32"></a>
    <nav class="nav" aria-label="Main">
      {navlink("/sell-side-advisory/", "Sell Your Business", active)}
      {navlink("/industries/", "Industries", active)}
      {navlink(TRACKER + "/", "Deal Tracker", active)}
      {navlink("/blog/", "Insights", active)}
      {navlink(RESOURCES + "/", "Resources", active)}
      {navlink("/about/", "About", active)}
      <a class="btn" href="{BOOK}">Book A Call</a>
    </nav>
  </div>
</header>"""


def navlink(href, label, active):
    return f'<a href="{href}" aria-current="page"><b>{label}</b></a>' if active == label else f'<a href="{href}">{label}</a>'


SITE = "https://drftadvisory.com"
NOINDEX = ("/thanks/", "/lp/", "/404", "/business-valuation/results/")


def robots_tag(path):
    """Live site: canonical address on drftadvisory.com; thank-you, ad landing and 404 pages stay out of search."""
    if path.startswith(NOINDEX): return '<meta name="robots" content="noindex">'
    return f'<link rel="canonical" href="{SITE}{path}">'


def write_sitemap():
    urls = []
    for f in sorted(HERE.rglob("index.html")):
        rel = "/" + str(f.parent.relative_to(HERE)).replace("\\", "/") + "/"
        rel = "/" if rel == "/./" else rel
        if rel.startswith(NOINDEX) or "/." in rel or rel.startswith(("/content/", "/assets/", "/downloads/")): continue
        urls.append(f"<url><loc>{SITE}{rel}</loc></url>")
    (HERE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n")
    return len(urls)


def page(title, desc, body, path, active="Industries", nopop=False, bare=False):
    if bare:
        header = f'<div class="lp-top"><div class="wrap"><a href="/" aria-label="DRFT Advisory home"><img src="/assets/img/drft-logo.png" alt="DRFT Advisory" width="204" height="30"></a></div></div>'
    else:
        header = HEADER(active)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{robots_tag(path)}
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="/assets/css/site.css">
</head>
<body{" data-nopop" if nopop or bare else ""}>

{header}
{body}
<footer class="site-footer on-navy">
  <div class="wrap">
    <div class="cols">
      <div class="brand">
        <img src="/assets/img/drft-logo-white.png" alt="DRFT Advisory" width="218" height="32">
        <div style="color:rgba(255,255,255,.85);max-width:340px">M&amp;A advisory for owners of industrial and service businesses.</div>
        <div><a href="tel:6155415243">(615) 541-5243</a> &middot; <a href="mailto:chris@drftadvisory.com">chris@drftadvisory.com</a></div>
      </div>
      <div class="col"><b>Sell Your Business</b><a href="/sell-side-advisory/">Sell-Side Advisory</a><a href="/exit-readiness/">Exit Readiness</a><a href="/business-valuation/">Confidential Valuation</a><a href="/buy-side-advisory/">For Buyers</a></div>
      <div class="col"><b>Industries</b>{"".join(f'<a href="/industries/#{slugify(g)}">{g}</a>' for g, _ in GROUPS)}</div>
      <div class="col"><b>Insights</b><a href="{TRACKER}/">Deal Tracker</a><a href="/blog/">Deal Write-Ups</a><a href="/deal-notes/">DRFT Deal Notes</a><a href="/industry-maps/">Industry Maps</a><a href="/resources/">Resources</a></div>
      <div class="col"><b>About</b><a href="/about/">DRFT Advisory</a><a href="/chris-mahder/">Chris Mahder</a><a href="/referral-partners/">Referral Partners</a><a href="/contact/">Contact</a><a href="/privacy/">Privacy Policy</a><a href="https://www.linkedin.com/in/christopher-mahder-18b94654/">LinkedIn</a></div>
    </div>
    <div class="legal">&copy; {YEAR} DRFT Biz Advisory LLC. All rights reserved. Not investment, legal or tax advice. Deal data updated {UPDATED}; deals are US acquisitions announced in {YEAR}, from company press releases and trade press.</div>
    <div class="legal">DRFT Biz Advisory LLC ("DRFT Advisory") is not a registered broker-dealer or investment adviser and is not a member of FINRA or SIPC. DRFT Advisory provides M&amp;A advisory services solely in connection with the transfer of ownership of eligible privately held companies, in reliance on the federal M&amp;A broker exemption under Section 15(b)(13) of the Securities Exchange Act of 1934. Nothing on this website is an offer to sell or a solicitation of an offer to buy any security, or constitutes investment, legal, tax or accounting advice.</div>
  </div>
</footer>
<script src="/assets/js/popup.js" defer></script>
</body>
</html>
"""


def slugify(s):
    return s.lower().replace(" ", "-")


def article(name):
    return "An" if name[0] in "AEIOU" or name.startswith("HVAC") else "A"


def tiles(by_state):
    mx = max(by_state.values()) if by_state else 1
    out = ['<div class="tiles" role="img" aria-label="US map of deals by state">']
    for st, (c, r) in dp.GRID.items():
        n = by_state.get(st, 0)
        lvl = ""
        if n:
            t = (n / mx) ** 0.5
            lvl = " l1" if t < 0.35 else " l2" if t < 0.6 else " l3" if t < 0.85 else " l4"
        out.append(f'<div class="tile{lvl}" style="grid-column:{c+1};grid-row:{r+1}" title="{st}: {n} deal{"s" if n != 1 else ""}">{st}{f"<b>{n}</b>" if n else ""}</div>')
    out.append("</div>")
    out.append('<div class="legend"><span><i style="background:var(--cream)"></i>No deals</span><span><i style="background:#c7d2e2"></i>Fewer</span><span><i style="background:var(--navy)"></i>More</span></div>')
    return "".join(out)


def bars(by_cat):
    rows = sorted(by_cat.items(), key=lambda kv: (-kv[1], kv[0]))
    mx = rows[0][1] if rows else 1
    return '<div class="bars">' + "".join(
        f'<div class="barrow"><span class="lab">{e(c)}</span><span class="track"><i style="width:{n / mx * 100:.1f}%"></i></span><b>{n}</b></div>' for c, n in rows) + "</div>"



# ---------- core-sector additions (Dec 2026 landing page plan) ----------
CORE = {
 "hvac": {"drivers": [('Maintenance Agreement Revenue', 'Maintenance plans are the most valuable revenue in the trade. Buyers separate agreement revenue from one-time calls and replacements and value the two very differently.'), ('End-Market Mix', 'Buyers look at your mix because it shapes how the business performs. Residential replacement follows weather and the age of installed equipment, new construction follows housing starts, and commercial service follows building activity and budgets. Know the split and how each has trended.'), ('Technician Retention', 'Skilled techs are the hardest thing to replace. Buyers look at turnover, tenure, pay structure and whether key people will stay after a sale.'), ('Lead Sources And Brand', 'Buyers look at where your work comes from: a recognized local brand and your own lead flow, or one builder or paid lead service.'), ('Owner Dependence', 'If you are the lead estimator, dispatcher and main customer contact, buyers price in that risk. A service manager who runs daily operations raises your value.'), ('Clean Books By Service Line', 'Break out revenue and margin by service, replacement, agreements and new construction, with owner expenses separated, so buyers can see what drives Adj. EBITDA.')]},
 "plumbing": {"drivers": [('Service And Repair Revenue', 'Residential service and repair calls, drain work and water heater replacement are the core of what buyers want. Track repeat customers and service agreements separately from project work.'), ('End-Market Mix', 'Buyers look at your mix because it shapes how the business performs. Residential service follows the installed base, new construction follows housing starts, and commercial work follows building activity. Know the split and how each has trended.'), ('Licensed Plumbers', 'Buyers check who holds the master license and how many licensed plumbers you have, and whether they stay after the sale.'), ('Lead Sources And Brand', 'Buyers look at where your work comes from: your own brand, reviews and call volume, or a few builders and general contractors.'), ('Owner Dependence', 'A service manager or GM who runs dispatch and estimating makes the business worth more to every buyer.'), ('Clean Books By Service Line', 'Separate service, replacement, commercial and new construction revenue and margins, with owner expenses broken out.')]},
 "electrical": {"drivers": [('Service Versus Project Revenue', 'Buyers will separate recurring service and maintenance from bid project work and look at each on its own. Know the split.'), ('End-Market Mix', 'Buyers look at your mix because it shapes backlog, margins and growth. Residential service, commercial and industrial maintenance, data centers, utilities and new construction each move on their own cycle. Know how much of your work depends on new building activity.'), ('Backlog And Bid Discipline', 'For project work, buyers look at backlog, win rates and margins on completed jobs. Jobs that came in under estimate are a red flag.'), ('Licensed Electricians', 'Buyers check who holds the master license, apprentice pipeline and whether key people will stay.'), ('Customer Concentration', 'Heavy dependence on one general contractor or facility owner is a risk buyers will price in.'), ('Owner Dependence', 'If you win the work and run the jobs, buyers will want a plan for who does that after the sale.')]},
 "pest": {"drivers": [('Contracted Recurring Revenue', 'Monthly and quarterly service agreements are the core of your value. Buyers separate contract revenue from one-time treatments and exclusions and value them very differently.'), ('End-Market Mix', 'Buyers look at your residential and commercial split because it shapes retention, route density and pricing. Commercial accounts can come with audit requirements and longer contracts, while residential books turn on retention and density. Know your mix by end market and service line.'), ('Customer Retention', "Buyers will ask for your cancellation rate by year and why customers leave. Track it now if you don't already."), ('Route Density', 'More stops per technician per day means better margins and easier integration. Buyers will map how your accounts cluster.'), ('Pricing Discipline', 'Annual price increases that you actually apply show buyers you can grow without adding customers.'), ('Licensing And Compliance', 'Buyers confirm your business license, certified applicators, chemical records and insurance history.')]},
 "garage": {"drivers": [('Service Agreement Revenue', 'Buyers separate maintenance plan revenue from repair and installation work and look at each on its own. Track the split.'), ('End-Market Mix', 'Buyers look at your mix because it shapes how the business performs. Residential repair and replacement follows the installed base, builder installs follow housing starts, and commercial doors and docks follow facility activity. Know the split and how it has trended.'), ('Customer Retention', "Buyers will ask for repeat and retention rates by year. Track them now if you don't already."), ('Route Density', 'Tightly clustered service areas mean better margins and easier integration for a buyer.'), ('Technician Headcount And Tenure', 'Skilled techs are hard to hire. Low turnover and a training program make the business worth more.'), ('Lead Sources And Brand', 'Buyers look at where your work comes from: your own brand and reviews, paid leads or a few builders.')]},
 "food": {"drivers": [('Recurring Supply Revenue', 'Repeat orders on scheduled delivery routes are the most valuable part of most foodservice distributors. Track reorder frequency and retention.'), ('End-Market Mix', 'Buyers look at your customer mix because it shapes order volume, margins and turnover. Independent restaurants, chains, national accounts, schools, healthcare and hospitality all buy differently and move on different cycles. Know your sales by customer type.'), ('Customer Concentration', 'A large chain or national account can be a great customer and a big risk. Buyers will look closely at the contract and how long you have held it.'), ('Manufacturer Lines', 'Strong positions with key equipment manufacturers and their reps are a real advantage. Buyers check which lines transfer after a sale.'), ('Design And Project Capability', 'A design and project team that wins repeat work from chains and institutions is hard to build. Buyers will ask whether it stays.'), ('Delivery And Warehouse Operations', 'Route density, delivery reliability and inventory management drive margin on the supply side.')]},
 "spec-dist": {"drivers": [('Repeat Customer Demand', 'Buyers will look at how much of your sales come from repeat customers versus one-off projects. Track the split.'), ('End-Market Mix', 'Buyers look at your sales by end market because it shapes how the business performs through a cycle. Industrial, commercial, institutional, residential and new construction customers each move on their own timing. Know the split and how it has trended.'), ('Supplier Lines', 'Exclusive or protected manufacturer lines are a real advantage. Buyers check which lines transfer after a sale.'), ('Value-Added Services', 'Fabrication, kitting, inventory management and technical support make customers sticky and lift margins.'), ('Customer Concentration', 'If one customer is a big share of sales, expect buyers to look closely at that relationship.'), ('Normalized Margins', 'Buyers adjust for pricing swings and one-time gains. Show gross margin over several years, not just the best one.')]},
 "landscape": {"drivers": [('Recurring Maintenance Contracts', 'Buyers will separate maintenance contracts from enhancement and install work and look at each on its own. Track the split.'), ('End-Market Mix', 'Buyers look at your customer mix because it shapes revenue stability, margins and seasonality. Commercial maintenance, HOA, residential and new construction install work each follow different drivers. Know the split and how it has trended.'), ('Contract Renewal Rate', 'Buyers will ask how many contracts renew each year and how many you lose on rebid.'), ('Snow And Enhancement Revenue', 'Snow and enhancement work can add margin, but buyers look at how much depends on weather and one-time projects.'), ('Crew Retention And Labor', 'Stable crews and a reliable labor pipeline lower risk for buyers.'), ('Route Density', 'Tightly clustered properties mean better margins and easier integration.')]},
 "waste": {"drivers": [('Recurring Collection Revenue', 'Buyers separate contracted collection revenue from roll-off and project work and look at each on its own.'), ('End-Market Mix', 'Buyers look at your revenue by line of business because it shapes pricing, volume and growth. Commercial, industrial, residential subscription, municipal contracts and construction roll-off each follow different drivers. Know the split.'), ('Route Density', "More lifts per route per day means better margins and an easier fit with a buyer's routes."), ('Disposal Access', 'Owning or having secure access to transfer stations and landfills is a real advantage. Buyers will look at your disposal costs and contracts.'), ('Municipal Contract Terms', 'Buyers check renewal dates, pricing escalators and whether contracts transfer after a sale.'), ('Fleet Condition', 'Truck age and maintenance records affect what buyers will pay and how much capex they plan for.')]},
 "cleaning": {"drivers": [('Contracted Recurring Revenue', 'Buyers will separate contracted janitorial revenue from one-time and project cleaning. Track the split.'), ('End-Market Mix', 'Buyers look at your customer mix because it shapes margins, contract length and growth. Healthcare, education, government, industrial and office customers each follow different drivers, including office occupancy. Know your mix by customer type.'), ('Contract Retention', 'Buyers will ask how many accounts renew each year and how many you lose on rebid.'), ('Customer Concentration', 'If one account is a big share of revenue, expect questions about the contract term and renewal history.'), ('Labor Retention And Compliance', 'Turnover, wage rates and employment practices are a major focus for buyers in this industry.'), ('Margins By Account', 'Know your margin by account. Buyers will look for unprofitable contracts carried at low prices.')]},
 "pool": {"drivers": [('Recurring Weekly Service', 'Buyers separate weekly route revenue from repair, renovation and construction work and look at each on its own.'), ('End-Market Mix', 'Buyers look at your mix because it shapes how the business performs. Residential service follows the installed base of pools, commercial pools follow facility budgets, and new construction follows housing and consumer spending. Know the split.'), ('Customer Retention', 'Buyers will ask for cancellation rates by year and why customers leave.'), ('Route Density', 'More stops per tech per day means better margins and easier integration.'), ('Repair Revenue Per Customer', 'Equipment repair and replacement sold to route customers shows a business that captures the full value of each account.'), ('Seasonality', 'Buyers look at how revenue holds up in the off-season, especially outside year-round markets.')]},
 "bp-dist": {
  "drivers": [('End-Market Mix', 'Buyers look at your sales by end market because it shapes how the business performs. Repair and remodel demand follows home values and the age of the housing stock, new construction follows housing starts, and commercial work follows its own building cycle. Know your mix and how each piece has trended.'), ("Repeat Demand Over Project Work", "Maintenance, repair and replacement orders that come back every year are worth more than one-off project volume. Track the split."),
              ("Customer Concentration", "Buyers discount a business when one contractor or builder is a big share of sales. Know your top-10 customer share."),
              ("Value-Added Services", "Cutting, kitting, fabrication and installation earn higher margins and make customers stickier. Report that revenue separately."),
              ("Supplier Relationships", "Buyers ask what happens if a key supplier changes terms or a line moves. Approved alternates protect value."),
              ("Normalized Margins", "Tariff and commodity swings can flatter or hurt one year. Buyers price steady-state Adj. EBITDA, so show the normal margin."),
              ("Local Contractor Relationships", "National distributors pay for relationships they can run through their own purchasing. Know which customers buy only from you.")],
  "faq": [("Should I sell to a national distributor or a PE-backed platform?", "It depends on what you want after closing. Strategic distributors often pay for purchasing savings and fold the business into their brand. PE platforms more often keep your name and team and may offer a share of future growth through rollover equity. Running both in the same process shows you which matters more in price and terms."),
          ("How do tariffs affect what my business is worth?", "Buyers look through one-time price spikes and dips. If tariffs lifted margins this year, expect them to normalize Adj. EBITDA back to a steady level. If tariffs squeezed margins, document the cost increase so you can make the case to add it back."),
          ("What if one customer is a big share of sales?", "It is common, and it does not stop a sale, but buyers price the risk. Contracts, long tenure and a plan to diversify all help. It is better to address it a year or two before going to market."),
          ("Will a buyer keep my brand and people?", "Many do, especially platforms building in a new region. It is a term you can negotiate, and it should be settled before you sign a letter of intent.")],
  "proof": "At Barclays, Chris covered building products and distribution companies in M&amp;A, debt and equity advisory."},
 "bp-mfg": {
  "drivers": [("Channel And Customer Concentration", "Heavy dependence on one big-box retailer or national dealer is the first risk buyers price. Know your share by channel."),
              ("Price Versus Volume", "Buyers separate growth from price increases and growth from more units sold. Volume growth is valued more."),
              ("Normalized Margins", "Commodity and tariff swings move margins year to year. Buyers value steady-state Adj. EBITDA, not the best year."),
              ("Plant Condition And Capex", "Deferred maintenance and capacity limits show up in diligence and in price. Know what the plant needs over the next few years."),
              ("Product Niche And Specification", "Products that are specified by architects or engineers, or hard to substitute, earn higher multiples than commodity lines."),
              ('End-Market Mix', 'Buyers look at your sales by end market because it shapes how the business performs. Repair and remodel follows existing homes, new construction follows starts, and commercial follows its own building cycle. Know the split and how each has trended.')],
  "faq": [("Who buys building products manufacturers?", "Larger strategic manufacturers adding product lines or regions, and private equity platforms building a group of related brands. Our live tracker shows who has been active this year."),
          ("Should I add new product lines before a sale?", "Be careful. Buyers usually value a business off one multiple. Adding a commodity line to a niche business can blur the story and lower the multiple on the whole company."),
          ("How do buyers treat a big-box customer?", "As both an asset and a risk. Long tenure and steady programs help; heavy concentration or recent program changes get discounted."),
          ("Do I need audited financials?", "Not always, but clean monthly financials and a quality-of-earnings review before going to market protect your price.")],
  "proof": "At Barclays, Chris covered building products and distribution companies in M&amp;A, debt and equity advisory."},
 "rental": {
  "drivers": [('End-Market Mix', 'Buyers look at which end markets your customers work in because it shapes utilization and rates. Infrastructure, industrial, utility, commercial and residential construction each move on their own cycle. Know your mix and how it has changed.'), ("Time Utilization", "How much of the fleet is on rent drives revenue per dollar of equipment. Buyers ask for it by category."),
              ("Fleet Age And Liquidation Value", "An older fleet means capex ahead. Buyers look at average age and what the fleet would sell for."),
              ("Specialty Versus General Rental", "Specialty niches like pumps, power, trench and climate control earn higher margins and attract more buyers."),
              ("Repeat Accounts", "Contractors and industrial customers who rent every year are worth more than one-time rentals."),
              ("Branch Density", "Locations near a buyer's existing footprint are worth more to that buyer. Know who operates near you."),
              ("Fleet Debt At Closing", "Equipment loans are paid off at closing, so what you take home depends on debt as much as on price.")],
  "faq": [("How do buyers value an older fleet?", "They look at earnings and at the fleet itself. An older fleet means more capex soon, which buyers take into account in price. Records of maintenance and a clear replacement plan help."),
          ("Do I need an equipment appraisal?", "Often yes for larger fleets, because buyers and lenders lean on liquidation value. Getting one early avoids surprises in diligence."),
          ("What happens to my fleet loans when I sell?", "They are typically paid off from the purchase price at closing. Know your payoff amounts so you can compare offers on what you actually take home."),
          ("Will the national rental companies make an offer?", "They are active buyers, especially of specialty businesses near their branches. Private equity platforms are also active. Our tracker shows who bought this year.")],
  "proof": "Chris spent three years leading acquisitions for a PE-backed services company, on the buyer's side of the table."},
 "diesel": {
  "drivers": [('End-Market Mix', 'Buyers look at which fleets you serve because it shapes how steady your bays stay. Waste, utility, government, food distribution, over-the-road and construction fleets each run on their own cycle. Know your mix and how it has trended.'), ("Recurring Preventive Maintenance", "Scheduled PM work for fleets is steadier than one-off repairs, and buyers value it more."),
              ("Fleet Contract Concentration", "A few large fleet customers can be a strength or a risk. Buyers ask whether contracts survive a change of owner."),
              ("Technician Bench", "Good techs are the scarcest asset in this industry. Tenure, certifications and retention plans all show up in price."),
              ("Mobile Service", "Mobile trucks extend reach without new buildings, and buyers building fleet networks look for them."),
              ("Owner Dependence", "Many owners are still turning wrenches. The less the shop depends on you day to day, the more it is worth."),
              ("Shop Real Estate", "Owning the building gives you options: sell it with the business, keep it and lease it back, or sell it separately.")],
  "faq": [("A platform called me about buying my shop. What now?", "Listen, but do not negotiate alone. One buyer's first offer is rarely its best. Knowing who else is buying in your region gives you a reference point before you answer."),
          ("Do I have to stay after the sale?", "Usually for a transition period, and sometimes longer if you keep a stake. How long, and in what role, is a term you can negotiate."),
          ("What happens to my building?", "You can include it, keep it and lease it to the buyer, or sell it separately. Each changes your proceeds and taxes differently, so decide before going to market."),
          ("How do I keep my techs through a sale?", "Buyers often fund retention bonuses for key techs. Planning who is told and when protects the team and the price.")],
  "proof": "Chris spent three years leading acquisitions for a PE-backed services company, on the buyer's side of the table."},
 "fls": {
  "drivers": [('End-Market Mix', 'Buyers look at your revenue by end market because it shapes inspection volume, pricing and growth. Commercial, healthcare, industrial, multifamily and residential customers carry different code requirements, and new construction follows building activity while existing buildings drive recurring inspections. Know the split.'), ("Recurring Inspection Revenue", "Inspection, testing and maintenance work that repeats every year is what buyers pay most for. Track it separately from installs."),
              ("Deficiency-To-Repair Conversion", "Inspections that turn into repair work show a business that captures the full value of each customer."),
              ("Service Mix", "Extinguisher, suppression, sprinkler, alarm and special hazard work each attract different buyers. Know your mix."),
              ("Licenses And Certified Techs", "Buyers check who holds the licenses and NICET certifications, and whether they stay after the sale."),
              ("Customer Concentration", "A broad base of commercial customers is worth more than a few large accounts."),
              ("Local Relationships", "Standing with local fire authorities and general contractors is hard for a new entrant to copy.")],
  "faq": [("Should I sell to a national consolidator or a smaller platform?", "National consolidators usually bring you under their brand; smaller platforms more often keep your name and your role. Decide which matters more to you before talks start, because it shapes which buyers to approach."),
          ("Will my techs and license holder stay?", "Buyers will ask. Retention agreements and a plan for who holds the licenses after closing protect the deal."),
          ("How is inspection revenue valued versus installs?", "Recurring inspection and service revenue is valued well above project and install revenue. The more of your revenue repeats each year, the higher the multiple."),
          ("What happens when my platform's owner sells?", "If you roll equity into a PE-backed platform, your second payout depends on that later sale. Look at how long the owner has held the platform before you roll.")],
  "proof": "Chris spent three years leading acquisitions for a PE-backed services company, on the buyer's side of the table."},
}
NOT_YET = [("Stay Informed", "DRFT Deal Notes every Friday: the week's deals and what they mean for owners.", "/deal-notes/", "Get Deal Notes"),
           ("See Where You Stand", "The free Exit Readiness Scorecard takes about 5 minutes.", "/exit-readiness/#program", "Take The Scorecard"),
           ("Get A Valuation Range", "A free estimate of what businesses like yours are trading for, given as a range.", "/business-valuation/", "Get A Free Estimate"),
           ("Get Ready To Sell", "Exit Readiness: each month we go through your numbers the way a buyer would, and work on the value drivers above.", "/exit-readiness/", "See Exit Readiness"),
           ("Growing By Acquisition?", "Buy-side help for owners who want to buy a competitor instead.", "/buy-side-advisory/", "See Buy-Side Help")]


def core_drivers(key, name):
    c = CORE[key]
    cards = "".join(f'<div class="card"><h3>{t}</h3><p>{d}</p></div>' for t, d in c["drivers"])
    return f"""<section class="section"><div class="wrap"><h2 class="h3">What Buyers Pay For In {e(name)}</h2>
  <p class="lead" style="font-size:16px;max-width:760px">What moves the price, and what you can do about it before a sale.</p>
  <div class="cardgrid">{cards}</div>
</div></section>"""


def core_not_yet(key):
    cards = "".join(f'<div class="card" style="background:#fff"><h3>{t}</h3><p>{d}</p><a class="link" href="{h}"><b>{l} &rarr;</b></a></div>' for t, d, h, l in NOT_YET)
    return f"""<section class="section" id="not-yet" style="background:var(--cream)"><div class="wrap"><h2 class="h3">Not Selling Yet? Know Your Number Like PE Owners Do</h2>
  <p class="lead" style="font-size:16px;max-width:760px">Private equity and corporate owners get a valuation read at least once a year and see how their numbers compare with competitors, so they know when to push, fix or sell. Independent owners rarely get either. Start here.</p>
  <div class="cardgrid">{cards}</div>
</div></section>"""


# One bio used everywhere (industry pages; /start/ carries the same text).
BIO = "DRFT brings large-cap investment banking quality to small business owners. If your goal is to sell to a public company or private equity, balance the scales with an advisor who has negotiated from all sides of the table. Before founding DRFT, Chris was VP of M&amp;A at FusionSite (a high-growth, multi-location site services company). He has sat on the buyer&#x27;s side and knows what buyers look for."


def core_faq(key, name):
    c = CORE[key]
    qs = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in c["faq"])
    return f"""<section class="section" style="padding-top:0"><div class="wrap two">
  <div><h2 class="h3">Owner Questions</h2><div class="faq">{qs}</div></div>
  <div><h2 class="h3">Why Work With Chris</h2><p class="lead" style="font-size:16px">{BIO}</p>
  <p style="margin-top:12px"><b style="color:var(--gold-deep);font-size:20px">40+</b> M&amp;A transactions closed &nbsp;&middot;&nbsp; <b style="color:var(--gold-deep);font-size:20px">$10Bn+</b> in deal value</p>
  <div class="actions"><a class="btn" href="/start/">Learn More</a></div></div>
</div></section>"""


def lead_form(name, slug):
    opts = "".join(f"<option>{s}</option>" for s in dp.STATES)
    inds = "".join(f'<option{" selected" if i[2] == name else ""}>{e(i[2])}</option>' for i in dp.INDUSTRIES)
    return f"""<form class="form" name="buyer-list" method="POST" data-netlify="true" netlify-honeypot="company_url" action="/thanks/">
<input type="hidden" name="form-name" value="buyer-list"><input type="hidden" name="page" value="{e(slug)}">
<p class="hp"><label>Leave this empty <input name="company_url" tabindex="-1" autocomplete="off"></label></p>
<div class="field"><label for="f-industry">Industry</label><select id="f-industry" name="industry">{inds}</select></div>
<div class="field"><label for="f-state">State</label><select id="f-state" name="state" required><option value="">Choose a state</option>{opts}</select></div>
<div class="field"><label for="f-email">Work Email</label><input id="f-email" type="email" name="email" required autocomplete="email" placeholder="you@company.com"></div>
<button class="btn" type="submit">Send Me The Buyer List</button>
</form>"""


def industry_page(ind, deals, plats, s, posts):
    key, slug, name, noun, srcs = ind
    group = GROUP_OF[key]
    by_deal = {i: p for p in sorted(posts, key=lambda p: -len(p["deal_ids"])) for i in p["deal_ids"]}
    by_buyer = {b: p for p in reversed(posts) for b in p["buyers"]}
    take = lambda p: f' <a class="takelink" href="{local_post(p)}">Read our take &rarr;</a>' if p else ""
    brand = lambda b: (f'<small>Incl. {e(", ".join(s["brands"][b]))}</small>' if s["brands"].get(b) else "")
    rows = "".join(f'<tr><td><b>{e(b)}</b>{brand(b)}{take(by_buyer.get(b))}</td><td>{e(s["owner"].get(b, ""))}</td><td class="num">{n}</td></tr>' for b, n in s["ranked"][:10])
    hold_rows = ""
    for h in s["hold"]:
        y = h["years"]; stage = "Exit window" if 4 <= y <= 6 else ("Past typical hold" if y > 6 else "Building")
        since = h["since"][:4] if h["prec"] == "year" else datetime.date.fromisoformat(h["since"]).strftime("%b %Y")
        hold_rows += f'<tr><td><b>{e(h["platform"])}</b></td><td>{e(h["sponsor"])}</td><td>{since}</td><td class="num">{y:.1f}</td><td class="num">{h["deals"]}</td><td style="padding-left:16px"><span class="tag{" hot" if stage == "Exit window" else ""}">{stage}</span></td></tr>'
    recent = sorted([d for d in deals if d["date_precision"] in ("day", "month")], key=lambda d: d["announced"], reverse=True)[:10]
    rec = "".join(
        f'<div class="deal"><div><span>{dp.fmt_date(d)}</span> &nbsp;<b>{e(d["buyer"])}</b> bought {e(d["target"])}'
        + (f' ({e(", ".join(x for x in [d["city"], d["state"]] if x))})' if d["state"] else "") + "</div><div>"
        + (f'<a href="{e(d["source_url"])}" rel="nofollow noopener" target="_blank">Source</a>' if d["source_url"].startswith("http") else "")
        + (" &middot;" + take(by_deal.get(d["id"])) if by_deal.get(d["id"]) else "") + "</div></div>" for d in recent)
    if s["by_cat"]:
        top_cn = max(s["by_cat"].values()); tops = sorted(c for c, n in s["by_cat"].items() if n == top_cn)
        lead_c = f"{tops[0]} leads with {top_cn}." if len(tops) == 1 else f"{', '.join(tops[:-1])} and {tops[-1]} are tied at {top_cn} each."
        where = f'<div><h2 class="h3">What They Are Buying</h2><p class="lead" style="font-size:16px">Deals grouped by what the target sells. {e(lead_c)}</p>{bars(s["by_cat"])}</div>'
    else:
        where = f'<div><h2 class="h3">Where They Are Buying</h2><p class="lead" style="font-size:16px">Deals by the target\'s home state.</p>{tiles(s["by_state"])}</div>'
    lead = f"{s['leaders'][0]} made {s['top_n']} of them." if len(s["leaders"]) == 1 else f"No single buyer made more than {s['top_n']}."
    caveat = f'<p style="border-left:4px solid var(--gold);padding-left:14px;max-width:760px">{CAVEATS[key]}</p>' if key in CAVEATS else ""
    steps = "".join(f'<div class="mini"><b>{n}</b><b>{t}</b><span>{d}</span></div>' for n, t, d in STEPS)
    posts_html = ""
    if posts:
        items = "".join(
            f'<a class="post" href="{local_post(p)}"><span class="d"><b>{datetime.date.fromisoformat(p["date"]).strftime("%d")}</b><span>{datetime.date.fromisoformat(p["date"]).strftime("%b")}</span></span>'
            f'<span class="b"><b>{e(p["title"])}</b><span>{e(p["summary"])}</span></span><span class="arrow" aria-hidden="true">&rarr;</span></a>' for p in posts[:4])
        posts_html = f'<section class="section" style="padding-top:0"><div class="wrap"><h2 class="h3">{e(name)} Deal Write-Ups</h2><div class="posts">{items}</div></div></section>'
    core = "faq" in CORE.get(key, {})
    if core:
        hero_actions = f'<div class="actions"><a class="btn" href="/start/">Thinking About Selling? See How It Works</a><a class="btn btn-ghost" href="#not-yet">Not Selling Yet? Start Here</a></div><p><a href="#buyer-list"><b>Get the buyers active in your state &rarr;</b></a> &nbsp;&middot;&nbsp; <a href="{TRACKER}/{slug}/">Open the live {e(name)} tracker &rarr;</a></p>'
    else:
        hero_actions = f'<div class="actions"><a class="btn" href="#buyer-list">Get The Buyers Active In Your State</a><a class="btn btn-ghost" href="{TRACKER}/{slug}/">Open The Live {e(name)} Tracker</a></div>'
    drivers_html = core_drivers(key, name) if key in CORE else ""
    not_yet_html = core_not_yet(key) if core else ""
    faq_html = core_faq(key, name) if core else ""
    after_form = ('<a href="/start/"><b>Thinking about a sale? See how DRFT runs one &rarr;</b></a>' if core
                  else f'<a href="{BOOK}"><b>Or book a 15-minute call with Chris &rarr;</b></a>')
    body = f"""<section class="page-hero">
  <div class="wrap">
    <div class="crumbs"><a href="/industries/">Industries</a> {f'&nbsp;/&nbsp; <a href="/industries/#{slugify(group)}">{group}</a> ' if group != name else ""}&nbsp;/&nbsp; {e(name)}</div>
    <div class="eyebrow">{e(name)} &middot; {YEAR} Buyer Landscape</div>
    <h1>Selling {article(name)} {e(name)} Business</h1>
    <p class="lead" style="max-width:720px">Private equity platforms and strategic buyers announced {s['total']} US {e(noun)} acquisitions so far this year. {e(lead)}</p>
    {caveat}
    {hero_actions}
    {('<div class="segs"><b>Segments we cover</b><div class="chips">' + "".join(f'<a class="chip" href="{u}">{e(seg_name(n))}</a>' for u, n in SEG_PAGES.get(key, [])) + '</div></div>') if SEG_PAGES.get(key) else ""}
  </div>
</section>
<section class="band on-navy"><div class="wrap"><div class="stats">
  <div><b>{s['total']}</b>Deals announced in {YEAR}</div><div><b>{s['buyers']}</b>Active buyers</div><div><b>{s['states']}</b>States with a deal</div><div><b>{len(s['window'])}</b>Platforms in the 4&ndash;6 year exit window</div>
</div><p class="livelink"><a href="{TRACKER}/{slug}/">Every {e(name)} deal, updated as they are announced, on the live DRFT Deal Tracker &rarr;</a></p></div></section>
{drivers_html}
{outlook.section(key, name)}
<section class="section"><div class="wrap two">
  <div><h2 class="h3">Most Active Buyers</h2><p class="lead" style="font-size:16px">Ranked by {YEAR} deals, with who owns them.</p>
  <div class="scroll"><table><thead><tr><th>Buyer</th><th>Owner</th><th class="num">Deals</th></tr></thead><tbody>{rows}</tbody></table></div></div>
  {where}
</div></section>
<section class="section on-navy"><div class="wrap two">
  <div><h2 class="h3" style="color:#fff">How DRFT Runs A Sale</h2><p class="lead">One advisor on your deal from the first call to closing. You see every offer, and we coordinate with your attorney and accountant.</p>
  <div><a class="btn" href="/start/">How We Work</a></div></div>
  <div><div class="minis">{steps}</div></div>
</div></section>
{not_yet_html}
<section class="section"><div class="wrap"><h2 class="h3">The Hold Clock</h2>
  <p class="lead" style="font-size:16px;max-width:760px;margin:8px 0 20px">How long each platform's private equity owner has held it. Owners usually sell in 4 to 6 years, and platforms in that window often push for growth before their own sale.</p>
  <div class="scroll"><table><thead><tr><th>Platform</th><th>Owner</th><th>Since</th><th class="num">Years</th><th class="num">{YEAR} Deals</th><th style="padding-left:16px">Stage</th></tr></thead><tbody>{hold_rows or '<tr><td colspan="6">No platform investment dates published yet.</td></tr>'}</tbody></table></div>
  <p style="font-size:14px;color:var(--soft);margin-top:12px">Only platforms whose owner and investment date were published are shown.</p>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap"><h2 class="h3">Recent {e(name)} Deals</h2>
  <div class="deals" style="margin-top:16px">{rec}</div>
  <p style="font-size:14px;color:var(--soft);margin-top:12px">Sources include company press releases and {e(srcs)}. <a href="{TRACKER}/{slug}/"><b>See the full tracker page &rarr;</b></a></p>
</div></section>
{posts_html}
{faq_html}
<section class="section on-navy" id="buyer-list"><div class="wrap" style="display:flex;flex-direction:column;gap:20px">
  <h2 class="h2">Get The Buyers Active In Your State</h2>
  <p class="lead" style="max-width:760px">Tell us your state and we'll send the {e(noun)} buyers that have bought near you, who owns them, and how long they've held. Free, from an M&amp;A advisor who has closed 40+ deals.</p>
  {lead_form(name, slug)}
  {after_form}
</div></section>"""
    title = f"Selling {article(name)} {name} Business: Who Is Buying in {YEAR} | DRFT Advisory"
    desc = f"{s['total']} US {noun} acquisitions in {YEAR}: the most active buyers, {'what they are buying' if s['by_cat'] else 'where they are buying'}, and which PE platforms are in their exit window."
    return page(title, desc, body, IND_URL(slug))


def hub(all_stats):
    total = sum(s["total"] for _, s in all_stats)
    sections = ""
    for g, keys in GROUPS:
        cards = ""
        for k in keys:
            if k not in BY_KEY: continue
            ind = BY_KEY[k]; s = next(s for i, s in all_stats if i[0] == k)
            cards += (f'<a class="icard" href="{IND_URL(ind[1])}"><b>{e(ind[2])}</b><span class="nums"><span><b>{s["total"]}</b>deals</span><span><b>{s["buyers"]}</b>buyers</span><span><b>{s["states"]}</b>states</span></span>'
                      f'<span class="take">{e(dp.takeaway(s))}</span><span class="go">See who is buying &rarr;</span></a>')
        sections += f'<div id="{slugify(g)}" style="scroll-margin-top:24px"><h2 class="h3" style="margin-bottom:20px">{g}</h2><div class="icards">{cards}</div></div>'
    body = f"""<section class="page-hero"><div class="wrap">
    <div class="eyebrow">Industries &middot; {YEAR} Buyer Landscape</div>
    <h1>Who Is Buying Businesses Like Yours?</h1>
    <p class="lead" style="max-width:720px">Pick your industry to see the most active buyers, where or what they are buying, how long their owners have held them, and the latest deals.</p>
  </div></section>
<section class="band on-navy"><div class="wrap"><div class="stats">
  <div><b>{total}</b>Deals tracked in {YEAR}</div><div><b>{len(all_stats)}</b>Industries</div><div><b>{len(GROUPS)}</b>Industry groups</div><div><b>{dp.AS_OF.strftime("%b %-d")}</b>Last updated</div>
</div><p class="livelink"><a href="{TRACKER}/">Open the live DRFT Deal Tracker for every deal as it is announced &rarr;</a></p></div></section>
<section class="section"><div class="wrap" style="display:flex;flex-direction:column;gap:64px">{sections}</div></section>
<section class="cta on-navy"><div class="wrap">
  <div style="flex:1 1 520px"><h2>Start The Conversation.</h2><p class="lead" style="margin-top:16px">Free, confidential and no obligation.</p></div>
  <div class="side"><a class="btn" href="{BOOK}">Get A Free 15-Minute Consultation</a><div style="font-size:17px">Or call or text Chris: <a href="tel:6155415243"><b>(615) 541-5243</b></a></div></div>
</div></section>"""
    return page(f"Industries: Who Is Buying in {YEAR} | DRFT Advisory", f"{total} US acquisitions tracked across {len(all_stats)} industrial and service industries in {YEAR}.", body, "/industries/")


def thanks():
    body = f"""<section class="page-hero"><div class="wrap"><div class="eyebrow">Request Received</div><h1>Thanks. We Have Your Request.</h1>
<p class="lead" style="max-width:720px">Chris will reply within one business day. If you would rather talk it through, book a 15-minute call.</p>
<div class="actions"><a class="btn" href="{BOOK}">Book A Call</a><a class="btn btn-ghost" href="/industries/">Back To Industries</a></div></div></section>"""
    return page("Thanks | DRFT Advisory", "Your request was received.", body, "/thanks/", active="", nopop=True)


# ---------- pages converted from the old site's copy (content/airo.json) ----------
import json, re
from html.parser import HTMLParser

OLD_IMG = "https://drftadvisory.com"
LOCAL_IMG = {"/airo-assets/images/team/chris-mahder-founder": "/assets/img/chris-mahder-headshot.jpg", "/airo-assets/images/pages/home/hero": "/assets/img/yard.jpg"}
VOID = {"img", "br"}


def local_img(s):
    """Old-site image path -> the copy kept in this repo (assets/img/site, WebP)."""
    if s in LOCAL_IMG: return LOCAL_IMG[s]
    pre = "/airo-assets/images/"
    if s.startswith(pre):
        rel = "assets/img/site/" + s[len(pre):].split("?")[0] + ".webp"
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), rel)): return "/" + rel
    return OLD_IMG + s if s.startswith("/airo-assets") else s
UNUSED_RESOURCES_BOX = """<section class="section tight" style="padding-bottom:0"><div class="wrap narrow"><a class="trackbox" href="https://resources.drftadvisory.com/"><span><b>Free: Getting Your P&amp;L Ready</b>A short video series and Excel templates that walk your P&amp;L from Net Income to Adj. EBITDA, the way a buyer reads it.</span><span class="go">Watch the series &rarr;</span></a></div></section>"""
def hero_aside(url):
    """Right-hand column of the service page heroes: the free P&L series, plus the confidential valuation where it is not the page itself."""
    cards = ['<a class="hcard" href="https://resources.drftadvisory.com/"><span class="hk">Free Video Series</span><b>Getting Your P&amp;L Ready</b>'
             '<span>Short videos and Excel templates that walk your P&amp;L from Net Income to Adj. EBITDA, the way a buyer reads it.</span><span class="go">Watch the series &rarr;</span></a>']
    if url != "/business-valuation":
        cards.insert(0, '<a class="hcard navy" href="/business-valuation/"><span class="hk">Free And Confidential</span><b>What Is Your Business Worth?</b>'
                        '<span>A high-level value range based on how buyers in your industry price deals. Nothing is shared with buyers.</span><span class="go">Get a confidential valuation &rarr;</span></a>')
    return f'<aside class="hero-aside">{"".join(cards)}</aside>'


SERVICE_PAGES = {"/sell-side-advisory", "/exit-readiness", "/business-valuation", "/buy-side-advisory"}
ABOUT_PAGES = {"/about", "/chris-mahder"}
INSIGHT_PAGES = {"/industry-maps"}


class Top(HTMLParser):
    """Split a fragment into its top-level elements: (tag, attrs dict, inner html)."""
    def __init__(self):
        super().__init__(convert_charrefs=False); self.nodes = []; self.depth = 0; self.buf = []; self.cur = None
    def _raw(self, tag, attrs, close=False):
        if close: return f"</{tag}>"
        return "<" + tag + "".join(f' {k}="{html.escape(v or "", quote=True)}"' if v is not None else f" {k}" for k, v in attrs) + ">"
    def handle_starttag(self, tag, attrs):
        if self.depth == 0:
            if tag in VOID: self.nodes.append((tag, dict(attrs), "")); return
            self.cur = (tag, dict(attrs)); self.buf = []; self.depth = 1; return
        self.buf.append(self._raw(tag, attrs))
        if tag not in VOID: self.depth += 1
    def handle_endtag(self, tag):
        if self.depth == 0 or tag in VOID: return
        self.depth -= 1
        if self.depth == 0: self.nodes.append((self.cur[0], self.cur[1], "".join(self.buf))); self.cur = None
        else: self.buf.append(self._raw(tag, (), True))
    def handle_data(self, d):
        if self.depth: self.buf.append(d)
        elif d.strip(): self.nodes.append(("p", {"data-loose": None}, d.strip()))
    def handle_entityref(self, n): self.handle_data(f"&{n};")
    def handle_charref(self, n): self.handle_data(f"&#{n};")


def top(fragment):
    p = Top(); p.feed(fragment); p.close(); return p.nodes


def text_of(inner):
    return html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()


def fix(inner):
    """Rewrite links and image addresses inside a fragment."""
    def href(m):
        h = m.group(1)
        if h.startswith("https://forms.drftadvisory.com/exit-readiness"): h = "/exit-readiness/#program"
        if h in ("#contact", "/#contact"): h = "/contact/"
        elif h.startswith("/") and not h.startswith("//"):
            path, sep, frag = h.partition("#")
            if path == "/youtube": path = "/blog"
            path = {"/blog/accel-kkr-point-of-rental": "/blog/accel-kkr-point-of-rental-investment", "/blog/opifex-synergy-advantage-equipment-rental": "/blog/opifex-synergy-advantage-permian-deal-review",
                    "/blog/qxo-deal-review-part-5": "/blog"}.get(path.rstrip("/"), path)
            if path.startswith("/data/Deal%20Notes%20-%20Late%20November%202026"): return 'href="/downloads/DRFT-Deal-Notes-Late-November-2026.pdf"'
            if path.startswith("/data/"): return f'href="{OLD_IMG}{h}"'
            h = (path.rstrip("/") + "/" if path != "/" else "/") + (sep + frag if sep else "")
        return f'href="{h}"'
    inner = re.sub(r'href="([^"]*)"', href, inner)
    def src(m):
        s = m.group(1)
        s = local_img(s)
        return f'src="{s}" loading="lazy"'
    return re.sub(r'src="([^"]*)"', src, inner)


def el(tag, inner, cls=""):
    return f'<{tag}{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>{fix(inner)}</{tag}>'


def stack_table(inner):
    """Label each cell with its column heading so wide tables stack into cards on phones."""
    heads = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<th[^>]*>(.*?)</th>", inner, re.S)]
    rows = re.findall(r"<tr>(.*?)</tr>", inner.split("</thead>", 1)[-1], re.S)
    if not heads or not rows:
        return "", inner
    width = max(len(re.findall(r"<td", r)) for r in rows)
    if width < 3:
        return "", inner
    def label(m):
        cells = re.findall(r"<td([^>]*)>(.*?)</td>", m.group(1), re.S)
        off = len(cells) - len(heads)
        out = []
        for i, (a, c) in enumerate(cells):
            j = i - off if off > 0 else i
            lab = heads[j] if 0 <= j < len(heads) and not (off > 0 and i == 0) else ""
            out.append(f'<td{a} data-label="{html.escape(lab)}">{c}</td>' if lab else f'<td{a}>{c}</td>')
        return "<tr>" + "".join(out) + "</tr>"
    head, sep, body = inner.partition("</thead>")
    body = re.sub(r"<tr>(.*?)</tr>", label, body, flags=re.S)
    return "stack", head + sep + body


def table(inner):
    cls, inner = stack_table(inner)
    return f'<div class="scroll">{el("table", inner, cls)}</div>'


def img(attrs):
    return f'<figure><img {fix(chr(115)+chr(114)+chr(99)+"=" + chr(34) + attrs.get("src", "") + chr(34))} alt="{e(attrs.get("alt", ""))}"></figure>'


def contact_form(name, intro_fields=""):
    return f"""<form class="form stack" name="{name}" method="POST" data-netlify="true" netlify-honeypot="company_url" action="/thanks/">
<input type="hidden" name="form-name" value="{name}">
<p class="hp"><label>Leave this empty <input name="company_url" tabindex="-1" autocomplete="off"></label></p>
<div class="field"><label for="c-name">Name</label><input id="c-name" name="name" required autocomplete="name"></div>
<div class="field"><label for="c-email">Email</label><input id="c-email" type="email" name="email" required autocomplete="email"></div>
<div class="field"><label for="c-phone">Phone</label><input id="c-phone" type="tel" name="phone" autocomplete="tel"></div>
{intro_fields}
<div class="field wide"><label for="c-msg">Message</label><textarea id="c-msg" name="message" rows="4" placeholder="Industry, location and anything else you want us to know"></textarea></div>
<button class="btn" type="submit">Send</button>
</form>"""


VAL_FIELDS = """<div class="field"><label for="c-co">Company</label><input id="c-co" name="company" autocomplete="organization"></div>
<div class="field"><label for="c-ind">Industry</label><input id="c-ind" name="industry"></div>
<div class="field"><label for="c-rev">Annual Revenue (Approx.)</label><input id="c-rev" name="revenue"></div>"""


def render_items(nodes):
    """Group a section's nodes into an intro, a set of cards (each started by an h3 or a loose label) and loose trailing content."""
    out, cards, cur = [], [], None
    def flush():
        nonlocal cur
        if cur: cards.append(cur); cur = None
    i = 0
    n_h3 = sum(1 for t, a, _ in nodes if t == "h3" or (t == "p" and "data-loose" in a))
    while i < len(nodes):
        t, a, inner = nodes[i]
        loose = t == "p" and "data-loose" in a
        if n_h3 >= 2 and (t == "h3" or loose):
            if loose and i + 1 < len(nodes) and nodes[i + 1][0] == "h3":
                flush(); cur = [f'<div class="kicker">{fix(inner)}</div>', el("h3", nodes[i + 1][2])]; i += 2; continue
            flush(); cur = [el("h3", inner)]; i += 1; continue
        piece = (img(a) if t == "img" else table(inner) if t == "table"
                 else f'<p>{el("a", inner).replace("<a ", chr(60) + "a class=" + chr(34) + "link" + chr(34) + " ", 1)}</p>' if t == "a"
                 else el("p", inner, "note") if loose else el(t, inner, a.get("class", "") if a.get("class") == "sublabel" else "proc" if t == "ol" and "<li><b>" in inner else ""))
        if t == "a": piece = f'<p><a class="link" href="{fix(chr(104)+"ref=" + chr(34) + a.get("href", "") + chr(34))[6:-1]}">{fix(inner)}</a></p>'
        (cur if cur is not None else out).append(piece)
        i += 1
    flush()
    return out, cards


PAIR_SECTIONS = {"What Kills Deals, and How We Prevent It": 0, "Why preparation matters": 2}  # heading: plain paragraphs before the label/text pairs start


def split_sections(markup):
    """Top-level sections. Some captured pages nest one <section> inside another; split at every tag so neither is lost."""
    return [s for s in re.split(r"</?section[^>]*>", markup) if s.strip()]


def is_label(node, nxt):
    """A short paragraph with no closing punctuation, followed by text or a list, was a small heading on the old site."""
    t, a, inner = node
    if t != "p" or "data-loose" in a or "<" in inner: return False
    s = text_of(inner)
    return bool(s) and len(s) <= 45 and s[-1] not in ".:?!" and ":" not in s and not re.match(r"(Updated|\(\d\)|[A-Z][a-z]+ \d{1,2}, \d{4})", s) and nxt is not None and nxt[0] in ("p", "ul", "ol")


def tidy(nodes, title):
    """Turn leftovers from the old site's layout back into headings, lists and cards."""
    nodes = [n for n in nodes if not (n[0] == "p" and re.fullmatch(r"More coming soon|[A-Z][a-z]+ \d{1,2}, \d{4}", text_of(n[2])))]
    if title in PAIR_SECTIONS:
        out, seen = [], 0
        for t, a, inner in nodes:
            if t != "p": out.append((t, a, inner)); continue
            k = seen - PAIR_SECTIONS[title]; seen += 1
            out.append(("h3", {}, inner) if k >= 0 and k % 2 == 0 else (t, a, inner))
        return out
    real = any(n[0] == "h3" and not (i + 1 < len(nodes) and nodes[i + 1][0] == "table") for i, n in enumerate(nodes))  # a table's own heading does not count
    out = []
    for i, n in enumerate(nodes):
        t, a, inner = n
        if is_label(n, nodes[i + 1] if i + 1 < len(nodes) else None):
            out.append(("p", {"class": "sublabel"}, inner) if real else ("h3", {}, inner)); continue
        if t == "ol": inner = re.sub(r"<li>\s*\d+\s*<p>(.*?)</p>", r"<li><b>\1</b>", inner)
        if t == "ul": inner = inner.replace("\u203a ", "").replace("&rsaquo; ", "")
        out.append((t, a, inner))
    return out


def profile_table(nodes):
    """The Typical Business Profile block: a heading, then label and value in turn."""
    k = next((i for i, (t, a, x) in enumerate(nodes) if t == "h3" and text_of(x) == "Typical Business Profile"), None)
    if k is None: return nodes, ""
    j = k + 1
    while j < len(nodes) and nodes[j][0] == "p" and "data-loose" in nodes[j][1]: j += 1
    cells = [x for _, _, x in nodes[k + 1:j]]
    if len(cells) < 4 or len(cells) % 2: return nodes, ""
    rows = "".join(f"<div><dt>{fix(cells[i])}</dt><dd>{fix(cells[i + 1])}</dd></div>" for i in range(0, len(cells), 2))
    return nodes[:k] + nodes[j:], f'<div class="profile"><h3>Typical Business Profile</h3><dl>{rows}</dl></div>'


def author_section(nodes):
    ps = [x for t, a, x in nodes if t == "p"]
    link = next((a.get("href", "") for t, a, x in nodes if t == "a"), "")
    photo = next((img(a) for t, a, x in nodes if t == "img"), "")
    return (f'<section class="section tight"><div class="wrap"><div class="author">{photo}<div><div class="eyebrow">{fix(ps[0])}</div>'
            f'<h2 class="h3">{fix(ps[1])}</h2><p class="role">{fix(ps[2])}</p>{"".join(el("p", x) for x in ps[3:])}'
            f'<p><a class="link" href="{link}">Connect on LinkedIn</a></p></div></div></div></section>')


def render_section(nodes, page, last):
    tags = [t for t, a, _ in nodes]
    h2s = [inner for t, a, inner in nodes if t == "h2"]
    title = text_of(h2s[0]) if h2s else ""
    if any(t == "p" and text_of(x) == "About the Author" for t, a, x in nodes):
        return author_section(nodes)
    if title == "Explore More" and not any(t == "a" for t, a, x in nodes): return ""  # its links sit in the next section
    # FAQ
    if any(t == "h4" for t in tags):
        qa = dict((q.strip(), a) for q, a in page.get("faq_click", []))
        items = ""
        i = 0
        while i < len(nodes):
            t, a, inner = nodes[i]
            if t == "h4":
                q = text_of(inner).rstrip("+−-").strip(); ans = ""
                j = i + 1
                while j < len(nodes) and nodes[j][0] == "p": ans += el("p", nodes[j][2]); j += 1
                if not ans and qa.get(q): ans = "".join(f"<p>{e(x)}</p>" for x in qa[q].split("\n\n"))
                if ans: items += f"<details><summary>{e(q)}</summary>{ans}</details>"
                i = j; continue
            i += 1
        return f'<section class="section tight"><div class="wrap narrow"><h2 class="h3">{e(title or "Frequently Asked Questions")}</h2><div class="faq">{items}</div></div></section>' if items else ""
    links = [(a.get("href", ""), inner) for t, a, inner in nodes if t == "a"]
    body_tags = [t for t in tags if t not in ("a", "h2")]
    # closing call to action
    if h2s and links and title != "Explore More" and len(body_tags) <= 2 and (last or title.lower().startswith("ready to explore a sale")) and not any(t in ("h3", "ul", "ol", "table", "img") for t in tags):
        ps = "".join(el("p", inner, "lead") for t, a, inner in nodes if t == "p")
        btns = "".join(f'<a class="btn{" btn-ghost" if k else ""}" href="{fix(chr(104)+"ref=" + chr(34) + h + chr(34))[6:-1]}">{fix(inner)}</a>' for k, (h, inner) in enumerate(links))
        return f'<section class="cta on-navy{" long" if len(title) > 28 else ""}"><div class="wrap"><div style="flex:1 1 520px"><h2>{e(title)}</h2><div style="margin-top:16px">{ps}</div></div><div class="side">{btns}</div></div></section>'
    # link list ("Explore More")
    if links and not any(t in ("h3", "ul", "ol", "table", "img") for t in tags) and len(links) >= 2 and len(body_tags) <= 1:
        label = title or next((text_of(inner) for t, a, inner in nodes if t == "p"), "")
        label = label or "Explore More"
        links = [(h, re.sub(r"^\s*<(p|span|div|strong|b)[^>]*>(.*?)</\1>\s*(?=<)", r"<h3>\2</h3>", x) if len(re.findall(r"<(?:p|span|div)\b", x)) > 1 and "<h3" not in x else x) for h, x in links]
        if any("<h3" in inner for _, inner in links):  # links that carry a heading and a description are cards, not chips
            cards = "".join(f'<a class="card" href="{fix(chr(104)+"ref=" + chr(34) + h + chr(34))[6:-1]}">'
                            + re.sub(r"(Learn more)\s*(?:→|&rarr;)?\s*$", r'<span class="go">\1 &rarr;</span>', fix(inner).strip()) + "</a>" for h, inner in links)
            return f'<section class="section tight"><div class="wrap"><h2 class="h3">{e(label)}</h2><div class="cardgrid">{cards}</div></div></section>'
        chips = "".join(f'<a class="chip" href="{fix(chr(104)+"ref=" + chr(34) + h + chr(34))[6:-1]}">{fix(inner)}</a>' for h, inner in links)
        return f'<section class="section tight"><div class="wrap"><div class="eyebrow" style="margin-bottom:14px">{e(label)}</div><div class="chips">{chips}</div></div></section>'
    rest = [n for n in nodes if not (n[0] == "h2" and n[2] == (h2s[0] if h2s else None))]
    if not h2s and len(rest) > 1 and rest[0][0] == "p" and rest[1][0] == "h3" and links:  # small promo: label, heading, text, buttons
        ps = "".join(el("p", x) for t, a, x in rest[2:] if t == "p")
        btns = "".join(f'<a class="btn{" btn-ghost" if k else ""}" href="{fix(chr(104)+"ref=" + chr(34) + h + chr(34))[6:-1]}">{fix(x)}</a>' for k, (h, x) in enumerate(links))
        return f'<section class="section tight"><div class="wrap"><div class="prose"><div class="eyebrow">{fix(rest[0][2])}</div><h2 class="h3">{fix(rest[1][2])}</h2>{ps}<div class="actions">{btns}</div></div></div></section>'
    rest, profile = profile_table(tidy(rest, title))
    out, cards = render_items(rest)
    # a table is too wide for a card, and closing text belongs under the grid, not inside the last card
    below = []
    for c in [c for c in cards if any("<table" in x for x in c)]:
        cards.remove(c); below += c
    if len(cards) >= 2 and not below:
        most = max(sum(x.startswith("<p") for x in c) for c in cards[:-1])
        while sum(x.startswith("<p") for x in cards[-1]) > max(most, 1) and cards[-1][-1].startswith("<p"): below.insert(0, cards[-1].pop())
    long = len(cards) == 4 and sum(len(text_of("".join(c))) for c in cards) > 2400  # four long columns read better two by two
    grid = f'<div class="cardgrid{" two-up" if long else ""}">{"".join(f"<div class={chr(34)}card{chr(34)}>{chr(10).join(c)}</div>" for c in cards)}</div>' if cards else ""
    head = f'<h2 class="h3">{fix(h2s[0])}</h2>' if h2s else ""
    return f'<section class="section tight"><div class="wrap"><div class="prose">{head}{"".join(out)}</div>{profile}{grid}{f"""<div class="prose after">{"".join(below)}</div>""" if below else ""}</div></section>'


def crumbs_for(url, title):
    parts = url.strip("/").split("/")
    names = {"building-products": "Building Products", "home-services": "Home Services", "commercial-services": "Commercial Services",
             "specialty-distribution": "Specialty Distribution", "manufacturing": "Manufacturing", "distribution": "Distribution"}
    out, path = [], ""
    for p in parts[:-1]:
        path += "/" + p; out.append(f'<a href="{path}/">{names.get(p, p.replace("-", " ").title())}</a>')
    return " &nbsp;/&nbsp; ".join(out + [e(title)]) if out else ""


def VAL_SECTION():
    """The valuation survey (moved here from deals.drftadvisory.com/valuation). Form and scripts live in content/valuation-form.html."""
    form = (HERE / "content" / "valuation-form.html").read_text()
    return ('<section class="section tight" id="valuation-form"><div class="wrap narrow vtool" id="vf-box"><h2 class="h3">Get My Free Valuation</h2>'
            '<p class="lead" style="font-size:17px;margin:8px 0 20px">Confidential. Nothing is shared with buyers. Four quick answers to start.</p>'
            + form + '</div></section>')


def valuation_results_page():
    body = '<div class="vtool vres">' + (HERE / "content" / "valuation-results.html").read_text() + '</div>'
    return page("Your Valuation Range | DRFT Advisory", "Your indicative business value range from DRFT Advisory.", body, "/business-valuation/results/", active="Sell Your Business", nopop=True)


def content_page(p, all_stats, faq):
    url = p["url"]
    p["faq_click"] = faq.get(url, [])
    secs = split_sections(p["html"])
    # the closing call to action goes last, after the "Explore More" links
    if len(secs) > 2 and "Explore More" in secs[-1][:60] and re.match(r"\s*<h2>Ready to explore a sale", secs[-2], re.I): secs[-1], secs[-2] = secs[-2], secs[-1]
    hero_nodes = top(secs[0]) if secs else []
    h1 = next((text_of(inner) for t, a, inner in hero_nodes if t == "h1"), p["title"].split("|")[0].strip()).rstrip(".")
    before, after, seen = [], [], False
    for t, a, inner in hero_nodes:
        if t == "h1": seen = True; continue
        (after if seen else before).append((t, a, inner))
    eyebrow = " &middot; ".join(fix(inner) for t, a, inner in before if t == "p" and text_of(inner) not in ("", "/"))
    leads = [inner for t, a, inner in after if t == "p" and "data-loose" not in a]
    badges = [inner for t, a, inner in after if t == "p" and "data-loose" in a]
    links = [(a.get("href", ""), inner) for t, a, inner in after if t == "a" and not text_of(inner).startswith("←")]
    btns = "".join(f'<a class="btn{" btn-ghost" if k else ""}" href="{fix(chr(104)+"ref=" + chr(34) + h + chr(34))[6:-1]}">{fix(inner)}</a>' for k, (h, inner) in enumerate(links[:3]))
    imgs = "".join(img(a) for t, a, inner in after if t == "img")
    crumbs = crumbs_for(url, re.sub(r" M&A Advisory$", "", h1))
    if url == "/exit-readiness":
        btns = '<a class="btn" href="#program">Get Started</a>' + btns.replace('class="btn"', 'class="btn btn-ghost"', 1)
    if url == "/sell-side-advisory":
        btns += '<a class="btn btn-ghost" href="/business-valuation/">Get A Confidential Valuation</a>'
    aside = hero_aside(url) if url in SERVICE_PAGES else ""
    hero = f"""<section class="page-hero{' split' if aside else ''}"><div class="wrap">{'<div class="hero-main">' if aside else ''}
    {f'<div class="crumbs">{crumbs}</div>' if crumbs else ''}
    {f'<div class="eyebrow">{eyebrow}</div>' if eyebrow else ''}
    <h1>{e(h1)}</h1>
    {''.join(el('p', l, 'lead') if k == 0 else el('p', l) for k, l in enumerate(leads))}
    {f'<div class="actions">{btns}</div>' if btns else ''}
    {f'<div class="badges">{"".join(f"<span>{fix(b)}</span>" for b in badges)}</div>' if badges else ''}
    {imgs}
  {'</div>' + aside if aside else ''}</div></section>"""
    band = ""
    key = next((k for pre, k in TRACK_FOR if url == pre or url.startswith(pre + "/")), None)
    if key and key in all_stats:
        s = all_stats[key]; ind = BY_KEY[key]
        band = f"""<section class="band on-navy"><div class="wrap"><div class="stats">
  <div><b>{s['total']}</b>{e(ind[2])} deals announced in {YEAR}</div><div><b>{s['buyers']}</b>Active buyers</div><div><b>{s['states']}</b>States with a deal</div>
  <div style="border-top-color:transparent;display:flex;align-items:center"><a class="btn" href="{IND_URL(ind[1])}">See Who Is Buying</a></div>
</div></div></section>"""
    body = hero + band
    if url == "/exit-readiness":
        import scorecard
        body += scorecard.trust_section() + scorecard.program_section()
    if url == "/business-valuation":
        body += VAL_SECTION()
    rest = secs[1:]
    for k, sec in enumerate(rest):
        body += render_section(top(sec), p, k == len(rest) - 1)
    active = "Sell Your Business" if url in SERVICE_PAGES else "About" if url in ABOUT_PAGES else "Insights" if url in INSIGHT_PAGES else "Industries"
    return page(p["title"], p["desc"], body, url + "/", active=active, nopop=(url == "/exit-readiness"))


def post_url(url):
    """Address of a post: its page on the deals site when it has moved there."""
    url = url.rstrip("/")
    return TRACKER + MOVED_POSTS[url] if url in MOVED_POSTS else url + "/"


def post_parts(post):
    cat, title, summary, date = post["meta"][0], post["meta"][1], post["meta"][2], post["meta"][3]
    read = next((m for m in post["meta"] if "min read" in m), "")
    h = post["html"]
    cut = h.find("<h3>Explore Topics</h3>")
    if cut > 0: h = h[:cut]
    h = re.sub(r"^\s*<a href=\"/blog\">Back to Blog</a>", "", h)
    nodes = top(h)
    lead_img = next((a for t, a, _ in nodes[:2] if t == "img"), None)
    return dict(cat=cat.title().replace("&Amp;", "&"), title=title, summary=summary, date=date, read=read, nodes=nodes, img=lead_img, url=post_url(post["url"]),
                iso=datetime.datetime.strptime(date, "%b %d, %Y").date().isoformat())


def is_banner(src):
    """True for a very wide header image (a title banner), which must be shown whole or its words get cut off."""
    f = HERE / src.lstrip("/")
    if not f.is_file() or f.suffix != ".webp": return False
    b = f.read_bytes()[:32]; n = lambda x: int.from_bytes(x, "little")
    w, h = {b"VP8X": lambda: (n(b[24:27]) + 1, n(b[27:30]) + 1), b"VP8 ": lambda: (n(b[26:28]) & 16383, n(b[28:30]) & 16383),
            b"VP8L": lambda: ((n(b[21:25]) & 16383) + 1, ((n(b[21:25]) >> 14) & 16383) + 1)}.get(b[12:16], lambda: (1, 1))()
    return w / h > 1.82


def post_card(pp):
    src = fix(chr(115)+"rc=" + chr(34) + pp["img"]["src"] + chr(34))[5:-16] if pp["img"] else ""
    tile = (f'<span class="tile-img{" banner" if is_banner(src) else ""}"><img src="{src}" alt="" loading="lazy"></span>' if pp["img"]
            else f'<span class="tile-img plain"><span>{e(pp["cat"])}</span></span>')
    return (f'<a class="pcard" href="{pp["url"]}" data-cat="{e(pp["cat"])}">{tile}<span class="meta"><b>{e(pp["cat"])}</b><span>{e(pp["date"])}</span></span>'
            f'<span class="ptitle">{e(pp["title"])}</span><span class="psum">{e(pp["summary"])}</span></a>')


def tracker_callout(pp):
    """Box on every write-up pointing to the live tracker, to the matching industry when the post's category names one."""
    hay = (pp.get("cat", "") + " " + pp.get("title", "")).lower()
    hit = next((i for i in dp.INDUSTRIES if i[2].lower() in hay), None)
    href, label = (f"{TRACKER}/{hit[1]}/", f"See every {hit[2]} deal we track") if hit else (f"{TRACKER}/", "See every deal we track")
    return (f'<a class="trackbox" href="{href}"><span><b>DRFT Deal Tracker</b>{e(label)}: buyers, maps and the latest announcements, updated as deals are announced.</span>'
            f'<span class="go">Open the tracker &rarr;</span></a>')


def post_page(pp, others):
    out = []
    nodes = pp["nodes"]
    for k, (t, a, inner) in enumerate(nodes):
        if t == "img": out.append(img(a))
        elif t == "table": out.append(table(inner))
        elif t == "a": out.append(f'<p><a class="link" href="{fix(chr(104)+"ref=" + chr(34) + a.get("href", "") + chr(34))[6:-1]}">{fix(inner)}</a></p>')
        elif t == "p" and "data-loose" in a:
            if text_of(inner) in ("#", "•") or text_of(inner).lower() == pp["title"].lower() or text_of(inner).startswith("<"): continue
            out.append(el("p", inner, "note"))
        elif t == "h1": continue
        else: out.append(el(t, inner))
    more = "".join(post_card(o) for o in others[:3])
    schema = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Article","headline":' + json.dumps(pp["title"]) + ',"datePublished":"' + pp["iso"]
              + '","author":{"@type":"Person","name":"Chris Mahder"},"publisher":{"@type":"Organization","name":"DRFT Advisory"}}</script>')
    body = f"""<article class="article"><div class="wrap narrow">
  <div class="crumbs"><a href="/blog/">Insights</a> &nbsp;/&nbsp; {e(pp["cat"])}</div>
  <div class="eyebrow" style="margin-top:20px">{e(pp["cat"])}</div>
  <h1>{e(pp["title"])}</h1>
  <div class="byline">{e(pp["date"])} &middot; Chris Mahder{f' &middot; {e(pp["read"])}' if pp["read"] else ''}</div>
  <div class="prose">{"".join(out)}</div>
  <p class="note" style="margin-top:28px">Not investment, legal or tax advice.</p>
  {tracker_callout(pp)}
  <div class="callout on-navy"><div><b>Thinking about a sale in the next few years?</b><span>Get a read on what businesses like yours are trading for.</span></div><a class="btn" href="{BOOK}">Book A Call</a></div>
</div></article>
<section class="section on-navy"><div class="wrap"><h2 class="h3" style="color:#fff;margin-bottom:24px">More Deal Write-Ups</h2><div class="pgrid three">{more}</div></div></section>{schema}"""
    return page(f'{pp["title"]} | DRFT Advisory', pp["summary"], body, pp["url"], active="Insights")


def blog_index(posts):
    cats = sorted({p["cat"] for p in posts})
    pills = '<button type="button" class="pill" aria-pressed="true" data-f="">All</button>' + "".join(f'<button type="button" class="pill" aria-pressed="false" data-f="{e(c)}">{e(c)}</button>' for c in cats)
    body = f"""<section class="page-hero" style="border-bottom:1px solid var(--line);padding-bottom:64px"><div class="wrap">
  <div class="eyebrow">DRFT Insights</div>
  <h1 style="font-weight:500;color:var(--ink)">Deal write-ups and analysis on M&amp;A in <em style="color:var(--gold-deep)">industrial and service businesses</em>.</h1>
  <p class="lead" style="max-width:760px">Who is buying, what they paid for and why, written for the owners running these businesses.</p>
</div></section>
<section class="section"><div class="wrap">
  <div class="filterbar"><h2>Recent Deal Write-Ups</h2><div class="pills" id="filters">{pills}</div></div>
  <div class="pgrid" id="posts">{"".join(post_card(p) for p in posts)}</div>
</div></section>
<section class="band on-navy" style="padding:56px 0"><div class="wrap" style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:20px 48px">
  <div style="flex:1 1 420px"><div style="font-size:26px;font-weight:600">DRFT Deal Notes</div><div class="lead" style="font-size:17px">The week's deals across every industry we cover, with write-ups on two or three of them.</div></div>
  <a class="btn" href="https://www.linkedin.com/in/christopher-mahder-18b94654/">Follow On LinkedIn</a>
</div></section>
<script>
(function(){{var f=document.getElementById('filters'),cards=document.querySelectorAll('#posts .pcard');f.addEventListener('click',function(ev){{var b=ev.target.closest('button');if(!b)return;
Array.prototype.forEach.call(f.children,function(x){{x.setAttribute('aria-pressed',x===b?'true':'false')}});var c=b.getAttribute('data-f');
Array.prototype.forEach.call(cards,function(k){{k.style.display=(!c||k.getAttribute('data-cat')===c)?'':'none'}})}})}})();
</script>"""
    return page("M&A Insights | Deal Write-Ups and Analysis | DRFT Advisory", "Deal write-ups and analysis on M&A in industrial and service businesses, written for owners.", body, "/blog/", active="Insights")


def contact_page():
    body = f"""<section class="page-hero"><div class="wrap"><div class="eyebrow">Contact</div><h1>Start The Conversation</h1>
<p class="lead" style="max-width:720px">Free, confidential and no obligation. Tell us a little about the business and Chris will reply within one business day.</p></div></section>
<section class="section tight"><div class="wrap two">
  <div>{contact_form("contact")}</div>
  <div><h2 class="h3">Prefer To Talk?</h2><p class="lead" style="font-size:17px">Call or text Chris: <a href="tel:6155415243"><b>(615) 541-5243</b></a></p><p><a href="mailto:chris@drftadvisory.com"><b>chris@drftadvisory.com</b></a></p><div><a class="btn" href="{BOOK}">Book A 15-Minute Call</a></div></div>
</div></section>"""
    return page("Contact | DRFT Advisory", "Contact DRFT Advisory for a free, confidential conversation about selling your business.", body, "/contact/", active="About", nopop=True)


def write(path, text):
    d = HERE / path.strip("/"); d.mkdir(parents=True, exist_ok=True); (d / "index.html").write_text(text)


def build_content(all_stats):
    D = json.loads((HERE / "content" / "airo.json").read_text())
    n = 0
    for p in D["pages"]:
        if not p.get("html") or p["url"] in RETIRED: continue
        write(p["url"], content_page(p, all_stats, D["faq"])); n += 1
    posts = sorted([post_parts(x) for x in D["posts"]], key=lambda x: x["iso"], reverse=True)
    for old in MOVED_POSTS: shutil.rmtree(HERE / old.strip("/"), ignore_errors=True)
    for k, pp in enumerate(posts):
        if pp["url"].startswith(TRACKER): continue
        write(pp["url"], post_page(pp, [o for o in posts if o is not pp and o["cat"] == pp["cat"]] + [o for o in posts if o is not pp and o["cat"] != pp["cat"]]))
    write("/blog", blog_index(posts)); write("/contact", contact_page())
    red = "".join(f"/industries/{i[1]} {IND_URL(i[1])} 301\n" for i in dp.INDUSTRIES)
    red += "".join(f"{old} {new} 301\n" for old, new in RETIRED.items() if old.rstrip("/") + "/" != new)
    red += "".join(f"{old} {TRACKER}{new} 301\n" for old, new in MOVED_POSTS.items())
    (HERE / "_redirects").write_text(red + "/youtube /blog/ 302\n")
    print(f"content pages {n}, posts {len(posts)}")


# ---------- tracker write-ups: link to the same post on this site's blog when it exists ----------
_BLOG = None
def local_post(p):
    global _BLOG
    if _BLOG is None:
        D = json.loads((HERE / "content" / "airo.json").read_text())
        _BLOG = [(x["meta"][1], post_url(x["url"])) for x in D["posts"]]
    norm = lambda t: set(re.findall(r"[a-z0-9]+", t.lower())) - {"the", "a", "of", "and", "to", "for", "its", "in", "on"}
    a = norm(p["title"])
    best, score = None, 0
    for title, url in _BLOG:
        b = norm(title); sc = len(a & b) / max(1, len(a | b))
        if sc > score: best, score = url, sc
    return best if score >= 0.5 else TRACKER + p["url"]


def deal_tracker_page(all_stats, all_deals, posts):
    from collections import Counter
    total = sum(s["total"] for _, s in all_stats)
    buyers = Counter(); owner = {}; inds = {}
    states = set()
    for ind, s in all_stats:
        for b, n in s["ranked"]:
            buyers[b] += n; owner.setdefault(b, s["owner"].get(b, "")); inds.setdefault(b, []).append(ind[2])
        states |= set(s["by_state"])
    top = "".join(f'<tr><td><b>{e(b)}</b><small>{e(", ".join(inds[b]))}</small></td><td>{e(owner[b])}</td><td class="num">{n}</td></tr>' for b, n in buyers.most_common(15))
    recent = sorted([(d, ind) for ind, ds in all_deals for d in ds if d["date_precision"] == "day"], key=lambda x: x[0]["announced"], reverse=True)[:20]
    rec = "".join(
        f'<div class="deal"><div><span>{dp.fmt_date(d)}</span> &nbsp;<b>{e(d["buyer"])}</b> bought {e(d["target"])}' + (f' ({e(", ".join(x for x in [d["city"], d["state"]] if x))})' if d["state"] else "")
        + f'</div><div><a href="{IND_URL(ind[1])}">{e(ind[2])}</a>' + (f' &middot; <a href="{e(d["source_url"])}" rel="nofollow noopener" target="_blank">Source</a>' if d["source_url"].startswith("http") else "") + "</div></div>" for d, ind in recent)
    bars_html = '<div class="bars">' + "".join(
        f'<a class="barrow" href="{IND_URL(ind[1])}"><span class="lab">{e(ind[2])}</span><span class="track"><i style="width:{s["total"] / max(x["total"] for _, x in all_stats) * 100:.1f}%"></i></span><b>{s["total"]}</b></a>'
        for ind, s in sorted(all_stats, key=lambda x: -x[1]["total"])) + "</div>"
    items = "".join(
        f'<a class="post" href="{local_post(p)}"><span class="d"><b>{datetime.date.fromisoformat(p["date"]).strftime("%d")}</b><span>{datetime.date.fromisoformat(p["date"]).strftime("%b")}</span></span>'
        f'<span class="b"><b>{e(p["title"])}</b><span>{e(p["summary"])}</span></span><span class="arrow" aria-hidden="true">&rarr;</span></a>' for p in posts[:6])
    body = f"""<section class="page-hero"><div class="wrap">
    <div class="eyebrow">DRFT Deal Tracker &middot; {YEAR} Buyer Landscape</div>
    <h1>Who Is Buying Businesses Like Yours?</h1>
    <p class="lead" style="max-width:720px">Private equity platforms and strategic buyers are acquiring service and industrial companies across the country. Pick your industry to see who is buying, where, and which buyers are likely paying up right now.</p>
    <div class="actions"><a class="btn" href="#buyer-list">Get The Buyers Active In Your State</a><a class="btn btn-ghost" href="/industries/">All {len(all_stats)} Industries</a></div>
  </div></section>
<section class="band on-navy"><div class="wrap"><div class="stats">
  <div><b>{total}</b>Deals tracked in {YEAR}</div><div><b>{len(buyers)}</b>Active buyers</div><div><b>{len(states)}</b>States with a deal</div><div><b>{len(all_stats)}</b>Industries, updated weekly</div>
</div></div></section>
<section class="section"><div class="wrap two">
  <div><h2 class="h3">Deals By Industry</h2><p class="lead" style="font-size:16px">Each row opens that industry's buyers, map and latest deals.</p>{bars_html}</div>
  <div><h2 class="h3">Most Active Buyers</h2><p class="lead" style="font-size:16px">Across every industry we track, with who owns them.</p>
  <div class="scroll"><table><thead><tr><th>Buyer</th><th>Owner</th><th class="num">Deals</th></tr></thead><tbody>{top}</tbody></table></div></div>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap"><h2 class="h3">Latest Deals</h2><div class="deals" style="margin-top:16px">{rec}</div></div></section>
<section class="section" style="padding-top:0"><div class="wrap"><div class="row between"><h2 class="h3">Our Take On Recent Deals</h2><a href="/blog/"><b>All write-ups &rarr;</b></a></div><div class="posts">{items}</div></div></section>
<section class="section on-navy" id="buyer-list"><div class="wrap" style="display:flex;flex-direction:column;gap:20px">
  <h2 class="h2">Get The Buyers Active In Your State</h2>
  <p class="lead" style="max-width:760px">Tell us your industry and state and we'll send the buyers that have bought near you, who owns them, and how long they've held. Free, from an M&amp;A advisor who has closed 40+ deals.</p>
  {lead_form(dp.INDUSTRIES[0][2], "deal-tracker")}
  <a href="{BOOK}"><b>Or book a 15-minute call with Chris &rarr;</b></a>
</div></section>
<section class="section tight"><div class="wrap narrow"><p class="note">Updated {UPDATED}. Deals are US acquisitions announced in {YEAR} that DRFT Advisory found in company press releases and trade press; each one links to its source. Prices and multiples are rarely disclosed for these deals, so none are shown. A business that does more than one trade can appear under each industry it serves; totals count it once per industry. Not investment, legal or tax advice.</p></div></section>"""
    return page(f"Who Is Buying Service and Industrial Businesses in {YEAR} | DRFT Deal Tracker", f"{total} US acquisitions tracked across {len(all_stats)} industries in {YEAR}: the most active buyers, where they are buying and the latest deals.", body, "/deal-tracker/", active="Deal Tracker")


def simple_page(path, title, desc, eyebrow, h1, lead, sections, active="Insights", nopop=False, actions=""):
    body = f"""<section class="page-hero"><div class="wrap"><div class="eyebrow">{eyebrow}</div><h1>{h1}</h1><p class="lead" style="max-width:720px">{lead}</p>{f'<div class="actions">{actions}</div>' if actions else ''}</div></section>{sections}"""
    return page(title, desc, body, path, active=active, nopop=nopop)


def deal_notes_page(posts):
    notes = [p for p in posts if p["title"].startswith("Deal Notes")]
    cards = "".join(post_card(p) for p in notes)
    secs = f"""<section class="section tight"><div class="wrap"><div class="prose"><h2 class="h3">What Is In Each Edition</h2>
<ul><li><b>Real Human Opinions:</b> a few paragraphs from Chris on the most interesting deals of the period.</li><li>A summary of each announced deal across the industries DRFT covers, with the rationale.</li><li>Written for lower middle market business owners.</li></ul></div></div></section>
<section class="section tight"><div class="wrap"><div class="filterbar"><h2>Editions</h2></div><div class="pgrid">{cards}</div></div></section>"""
    return simple_page("/deal-notes/", "DRFT Deal Notes | DRFT Advisory", "DRFT Deal Notes: a roundup of announced deals across industrial and service industries, with DRFT's take.", "DRFT Deal Notes",
                       "The Deals That Matter To Owners, In One Read", "A roundup of the deals announced across every industry we cover, with our take on the ones that matter most.", secs,
                       actions='<a class="btn" href="https://www.linkedin.com/in/christopher-mahder-18b94654/">Follow On LinkedIn</a><a class="btn btn-ghost" href="/blog/">All Write-Ups</a>')


# The video series, templates and download form are the same as resources.drftadvisory.com.
VIDEOS = [(1, "Presentation Matters", "J5BtTLE_W2E", "part1.jpg", "Same numbers, presented two ways. Why a clean P&L and revenue chart shape a buyer's first impression."),
          (2, "How A Buyer Reads Your P&L", "PDeTEc0o1l8", "part2.jpg", "The questions a buyer asks, line by line, before they ever talk about price."),
          (3, "From Net Income To Adj. EBITDA", "4rjru8O52b0", "", "The most important number in a sale, and how Dummy Plumbing Co. finds $254k its P&L doesn't show."),
          (4, "Personal Add-Backs", "", "", "The truck, the kitchen remodel, the trip to Italy: which personal costs a buyer will actually believe."),
          (5, "Owner Comp And Rent", "", "", "Resetting your pay and your rent to market, and why both can cut either way."),
          (6, "One-Time Items", "", "", "When a big, ugly expense really was one-time, and when a buyer won't agree."),
          (7, "Non-Operating Items", "", "", "Why good news like an insurance payout comes out of Adj. EBITDA."),
          (8, "What Makes It Worth More", "", "", "Same earnings, a million dollars apart. The eight drivers behind your multiple.")]
DUMMY_NOTE = "Dummy Plumbing Co. is a fictional company and all figures are illustrative. These videos and templates are educational and are not a valuation, offer, or accounting, tax, legal or investment advice."


def resources_page():
    vids = ""
    for part, title, yt, img, blurb in VIDEOS:
        if yt:
            media = f'<div class="vframe"><iframe src="https://www.youtube-nocookie.com/embed/{yt}" title="{e(title)}" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>'
        else:
            inner = f'<img src="/assets/img/resources/{img}" alt="">' if img else f'<p class="ph"><b>PART {part}</b>{e(title)}</p>'
            media = f'<div class="vframe soon">{inner}<span>Coming soon</span></div>'
        vids += f'<article class="vid">{media}<p class="part">PART {part}</p><h3>{e(title)}</h3><p>{e(blurb)}</p></article>'
    form = """<form class="form stack" name="resources-download" method="POST" data-netlify="true" netlify-honeypot="company_url" action="/resources/thanks/">
<input type="hidden" name="form-name" value="resources-download">
<p class="hp"><label>Leave this empty <input name="company_url" tabindex="-1" autocomplete="off"></label></p>
<div class="field wide"><label for="r-name">Name</label><input id="r-name" name="name" required autocomplete="name"></div>
<div class="field wide"><label for="r-email">Email</label><input id="r-email" type="email" name="email" required autocomplete="email"></div>
<div class="field wide"><label for="r-co">Company</label><input id="r-co" name="company" autocomplete="organization"></div>
<div class="field wide"><label for="r-timing">Thinking about selling?</label><select id="r-timing" name="timing"><option value="">Choose one</option><option>In the next 12 months</option><option>In 1 to 3 years</option><option>3+ years out</option><option>Just learning</option></select></div>
<button class="btn" type="submit">Get The Templates</button>
<p style="font-size:14px;color:var(--soft);margin:0;flex:1 1 100%">We'll only use this to send you DRFT Advisory resources. No spam. <a href="/privacy/">Privacy Policy</a>.</p>
</form>"""
    items = [("Deal Tracker", f"Who is buying in {len(dp.INDUSTRIES)} industries: the most active buyers, where they are buying and the latest deals.", TRACKER + "/", "Open the live tracker"),
             ("Exit Readiness Scorecard", "Not ready to talk yet? Score yourself first with the free scorecard.", "/exit-readiness/#program", "Take the scorecard"),
             ("Confidential Valuation", "A confidential, high-level valuation based on how buyers in your industry price deals. No cost, no obligation.", "/business-valuation/", "Start my free valuation"),
             ("Industry Maps", "Maps tracking private equity consolidation and geographic competition across industries we cover.", "/industry-maps/", "View the maps"),
             ("DRFT Deal Notes", "A roundup of announced deals across the industries we cover, with our take.", "/deal-notes/", "Read the latest"),
             ("Deal Write-Ups", "Perspectives on selling your business, what buyers look for, and how to maximize value when the time comes.", "/blog/", "Read the write-ups")]
    cards = "".join(f'<a class="icard" href="{u}"><b>{e(t)}</b><span class="take">{e(d)}</span><span class="go">{e(g)} &rarr;</span></a>' for t, d, u, g in items)
    secs = f"""<section class="section tight" id="videos"><div class="wrap"><h2 class="h3">The Series</h2><p class="lead" style="font-size:17px;margin:8px 0 24px">Watch in order. Each part is a few minutes long.</p><div class="vgrid">{vids}</div></div></section>
<section class="section tight" id="downloads" style="background:var(--cream);padding:64px 0;margin-top:64px"><div class="wrap two">
  <div><h2 class="h3">Free Templates</h2><p class="lead" style="font-size:17px">Enter your name and email and we'll take you straight to the downloads.</p>
  <ul class="files"><li><b>Adj. EBITDA Calculator</b><span>Walk your P&amp;L from Net Income to EBITDA to Adj. EBITDA. Blank version plus one pre-filled with Dummy Plumbing Co.</span></li>
  <li><b>Worked examples</b><span>Dummy Plumbing Co.'s personal add-backs and owner comp and rent files from Parts 4 and 5.</span></li>
  <li class="soon"><b>Value Drivers Scorecard</b><span>Score your business on the eight things buyers use to set your multiple. Coming with Part 8.</span></li></ul></div>
  <div>{form}</div>
</div></section>
<section class="section tight" style="padding-top:64px"><div class="wrap"><h2 class="h3" style="margin-bottom:20px">More Tools And Reading</h2><div class="icards">{cards}</div>
<p style="font-size:14px;color:var(--soft);margin:28px 0 0;max-width:860px">{DUMMY_NOTE}</p></div></section>"""
    return simple_page("/resources/", "Getting Your P&L Ready | DRFT Advisory Resources", "Free videos and Excel templates from DRFT Advisory to help business owners get their P&L ready for a sale, from Net Income to Adj. EBITDA.",
                       "Free Video Series + Templates", "Getting Your P&amp;L Ready",
                       "Short videos for business owners thinking about selling. Learn how a buyer reads your P&amp;L, how to get from Net Income to Adj. EBITDA, and which add-backs will hold up. Every example uses Dummy Plumbing Co., a fictional $5.0mm plumbing company.",
                       secs, actions='<a class="btn" href="#downloads">Get The Free Templates</a>')


def resources_thanks():
    files = [("DRFT-Adj-EBITDA-Calculator-Blank.xlsx", "Adj. EBITDA Calculator (blank)", "Excel · your numbers, from Net Income to Adj. EBITDA"),
             ("DRFT-Adj-EBITDA-Calculator-Example.xlsx", "Adj. EBITDA Calculator (Dummy Plumbing Co. example)", "Excel · the version used in Part 3"),
             ("Example-Personal-Add-Backs.xlsx", "Worked example: personal add-backs", "Excel · from Part 4"),
             ("Example-Owner-Comp-and-Rent.xlsx", "Worked example: owner comp and rent", "Excel · from Part 5")]
    dl = "".join(f'<a class="icard" href="/downloads/{f}" download><b style="font-size:18px">{e(t)}</b><span class="take">{e(d)}</span><span class="go">Download &darr;</span></a>' for f, t, d in files)
    secs = f"""<section class="section tight"><div class="wrap"><div class="icards">{dl}</div>
<p style="margin:28px 0 8px">Not sure which of your add-backs will hold up? <a href="{BOOK}">Book a free 15-minute call</a>.</p><p><a href="/resources/">&larr; Back to the videos</a></p>
<p style="font-size:14px;color:var(--soft);margin:20px 0 0;max-width:860px">Dummy Plumbing Co. is a fictional company and all figures are illustrative. Educational only; not a valuation, offer, or accounting, tax, legal or investment advice.</p></div></section>"""
    return simple_page("/resources/thanks/", "Your Templates | DRFT Advisory Resources", "Download the DRFT Advisory templates.", "Thanks", "Here Are Your Templates",
                       "Start with the pre-filled calculator to see how it works, then type your own numbers over the blue cells in the blank one.", secs, nopop=True)


def referral_page():
    secs = f"""<section class="section tight"><div class="wrap two">
  <div><h2 class="h3">Who We Work With</h2><div class="prose"><p>We partner with owners of industrial and commercial businesses with more than $2 million in revenue. We focus on businesses in fragmented industries and know the value of a strong local brand.</p>
  <p>We offer free 15-minute consultations and high-level valuations to confirm whether there is a fit.</p></div>
  <div class="chips">{"".join(f'<a class="chip" href="{u}">{t}</a>' for t, u in [("Building Products", "/building-products/"), ("Home Services", "/home-services/"), ("Commercial Services", "/commercial-services/"), ("Specialty Distribution", "/specialty-distribution/")])}</div></div>
  <div><h2 class="h3">Make An Introduction</h2>{contact_form("referral")}</div>
</div></section>"""
    return simple_page("/referral-partners/", "Referral Partners | DRFT Advisory", "DRFT Advisory works with accountants, attorneys and wealth managers who serve business owners.", "Referral Partners",
                       "Know An Owner Thinking About Selling?", "We also work with referral partners including accountants, attorneys and wealth managers who serve business owners.", secs, active="About", nopop=True)


def landing_page(path, form_name, src, D, extra="", form="", proof=""):
    p = next(x for x in D["pages"] if x["url"] == src)
    secs = re.findall(r"<section>(.*?)</section>", p["html"], flags=re.S)
    nodes = top(secs[0])
    h1 = next(text_of(i) for t, a, i in nodes if t == "h1")
    seen = False; lead = ""
    for t, a, i in nodes:
        if t == "h1": seen = True
        elif seen and t == "p" and "data-loose" not in a and not lead: lead = fix(i)
    bullets = ""
    for sec in secs[1:]:
        m = re.search(r"<ul>(.*?)</ul>", sec, flags=re.S)
        if m: bullets = fix(m.group(1)); break
    faq = "".join(f"<details><summary>{e(q)}</summary>{''.join(f'<p>{e(x)}</p>' for x in a.split(chr(10) * 2))}</details>" for q, a in D["faq"].get(src, [])[:3])
    body = f"""<section class="page-hero"><div class="wrap two" style="align-items:flex-start">
  <div><h1 style="font-size:clamp(34px,4.2vw,48px)">{e(h1)}</h1><p class="lead">{lead}</p>{extra}{f'<ul class="ticks">{bullets}</ul>' if bullets else ''}</div>
  <div><div class="program" style="display:block"><h2 class="h3" style="margin-bottom:16px">Start With A Confidential Conversation</h2>{form or contact_form(form_name)}</div></div>
</div></section>
{proof or f'<section class="band on-navy"><div class="wrap"><div class="stats"><div><b>40+</b>M&amp;A transactions closed</div><div><b>{sum(1 for _ in dp.INDUSTRIES)}</b>Industries tracked</div><div><b>Free</b>15-minute consultation</div></div></div></section>'}
{f'<section class="section tight"><div class="wrap narrow"><h2 class="h3">Frequently Asked Questions</h2><div class="faq">{faq}</div></div></section>' if faq else ''}"""
    return page(p["title"], p["desc"], body, path, active="", bare=True)


def not_found():
    body = f"""<section class="page-hero"><div class="wrap"><div class="eyebrow">Page Not Found</div><h1>That Page Has Moved Or Does Not Exist</h1>
<p class="lead" style="max-width:720px">Try one of these instead.</p><div class="actions"><a class="btn" href="/">Home</a><a class="btn btn-ghost" href="/industries/">Industries</a><a class="btn btn-ghost" href="/blog/">Insights</a><a class="btn btn-ghost" href="/contact/">Contact</a></div></div></section>"""
    return page("Page Not Found | DRFT Advisory", "Page not found.", body, "/404.html", active="", nopop=True)


def privacy_page():
    """Same policy text as deals.drftadvisory.com/privacy/."""
    secs = """<section class="section tight"><div class="wrap narrow"><div class="prose">
<p>DRFT Biz Advisory LLC, doing business as DRFT Advisory ("DRFT," "we," "us"), respects your privacy. This policy explains what we collect, how we use it and the choices you have. It applies to drftadvisory.com, deals.drftadvisory.com, our online forms and our lead forms on Facebook and Instagram.</p>
<h2>What We Collect</h2>
<ul><li>Information you give us: your name, email, phone number, company, industry, state, and details about your business such as sales range and sale timing.</li>
<li>Information collected automatically: pages visited, device and browser type, and referring links, gathered through cookies and the Meta pixel.</li></ul>
<h2>How We Use It</h2>
<ul><li>To respond to your request, schedule calls and assess whether our services fit your business.</li>
<li>To send the materials you asked for, such as buyer lists, valuations and scorecards.</li>
<li>To follow up about DRFT services. You can opt out at any time.</li>
<li>To measure and improve our website and advertising.</li></ul>
<h2>How We Share It</h2>
<ul><li>We do not sell your personal information.</li>
<li>We do not share your business information with buyers or investors without your permission.</li>
<li>We use service providers to run our forms, website, scheduling, email and advertising, including Meta, Netlify, Tally and Calendly. They process information on our behalf under their own privacy terms.</li>
<li>We may disclose information if required by law.</li></ul>
<h2>Cookies and Advertising</h2>
<p>We use the Meta pixel to understand how visitors use our site and to show relevant ads on Facebook and Instagram. You can limit this through your browser settings and your Meta ad preferences.</p>
<h2>Retention and Security</h2>
<p>We keep your information for as long as needed for the purposes above and take reasonable steps to protect it. No method of storage or transmission is completely secure.</p>
<h2>Your Choices</h2>
<p>To access, correct or delete your information, or to stop receiving emails from us, contact <a href="mailto:chris@drftadvisory.com">chris@drftadvisory.com</a>.</p>
<h2>Children</h2>
<p>Our services are for business owners and are not directed to anyone under 18.</p>
<h2>Changes</h2>
<p>We may update this policy and will post the new effective date here.</p>
<h2>Contact</h2>
<p>DRFT Advisory · <a href="mailto:chris@drftadvisory.com">chris@drftadvisory.com</a></p>
</div></div></section>"""
    return simple_page("/privacy/", "Privacy Policy | DRFT Advisory", "How DRFT Advisory collects, uses and shares information from its website and forms.", "Privacy",
                       "DRFT Advisory Privacy Policy", "Effective December 15, 2026", secs, active="About", nopop=True)


PROGRAM = """<div class="program" style="margin:8px 0 20px"><div><div class="price">$500</div><div>per month, for six months</div></div>
<ul style="flex:1 1 260px"><li>Call, text, or email me anytime about what's going on in the business.</li><li>You send me your numbers each month.</li><li>At month end, we sit down and go through the results the way a buyer would.</li></ul></div>"""


def build_extra(all_stats_list, all_deals, tracker_posts):
    D = json.loads((HERE / "content" / "airo.json").read_text())
    posts = sorted([post_parts(x) for x in D["posts"]], key=lambda x: x["iso"], reverse=True)
    write("/deal-notes", deal_notes_page(posts)); write("/referral-partners", referral_page()); write("/privacy", privacy_page()); write("/business-valuation/results", valuation_results_page())
    write("/lp/sell", landing_page("/lp/sell/", "lp-sell", "/sell-side-advisory", D))
    import scorecard
    write("/lp/exit-readiness", landing_page("/lp/exit-readiness/", "lp-exit-readiness", "/exit-readiness", D, extra=scorecard.BYLINE + PROGRAM, proof=scorecard.trust_section(photo=False),
          form=scorecard.start_form("lp-exit-readiness", "Send") + '<script src="/assets/js/start-form.js" defer></script>'))
    (HERE / "404.html").write_text(not_found())
    with open(HERE / "_redirects", "a") as f: f.write("/exit-readiness-scorecard /exit-readiness/ 302!\n/about /start/ 302!\n/chris-mahder /start/ 302!\n/how-we-work /start/ 301\n/next-steps /start/ 301\n/nextsteps /start/ 301\n/deals https://deals.drftadvisory.com/ 301\n/deal-tracker https://deals.drftadvisory.com/ 301\n/deal-tracker/* https://deals.drftadvisory.com/ 301\n/resources https://resources.drftadvisory.com/ 301\n/resources/* https://resources.drftadvisory.com/ 301\n/data/Deal%20Notes%20-%20Late%20November%202026_2.pdf /downloads/DRFT-Deal-Notes-Late-November-2026.pdf 301\n")


CAL_RE = re.compile(r'<a([^>]*?)href="https://calendly\.com/[^"]*"([^>]*)>(.*?)</a>', re.S)


def calendly_to_start(html):
    """Older Calendly links in the converted copy become Learn More links to /start/; contact.py then adds the
    "Ask Chris a Question" and "Schedule a Call" pair where it belongs."""
    def sub(m):
        pre, post, inner = m.group(1), m.group(2), m.group(3)
        attrs = pre + post
        if "data-book" in attrs: return m.group(0)  # current booking links (contact.py) stay as they are
        text = re.sub(r"<[^>]+>", "", inner).strip()
        if not text:
            new_inner = inner
        elif 'class="btn' in attrs or "class='btn" in attrs:
            new_inner = "Learn More"
        elif text[:1].islower():
            new_inner = "start here"
        else:
            new_inner = "Learn more &rarr;"
            if inner.lstrip().startswith("<b>"):
                new_inner = "<b>" + new_inner + "</b>"
        return f'<a{pre}href="/start/"{post}>{new_inner}</a>'
    return CAL_RE.sub(sub, html)




# While /about/ and /chris-mahder/ redirect to /start/ (see _redirects), keep links from pointing at them.
ABOUT_HIDDEN = True
LINK_FIXES = [
    (r'\s*<a href="/about/"(?: aria-current="page")?>(?:<b>)?About(?:</b>)?</a>', ""),                  # nav item (Learn More already goes to /start/)
    (r'<a href="/chris-mahder/">Chris Mahder</a>', ""),                                                    # footer
    (r'<a href="/about/">DRFT Advisory</a>', '<a href="/start/">DRFT Advisory</a>'),                       # footer
    (r'<a class="btn( btn-ghost)?" href="/about/">(?:About DRFT Advisory|More About Us)</a>', r'<a class="btn\1" href="/start/">Learn More</a>'),
    (r'\s*<a class="chip" href="/about/">About DRFT</a>', ""),
    (r'\s*<a class="link" href="/chris-mahder/">Career &amp; Transaction Highlights</a>', ""),
]
ALWAYS_FIXES = [
    (r'href="/(?:sell-side-advisory|contact)/"([^>]*)>(Request a confidential valuation)', r'href="/business-valuation/"\1>\2'),
    (r'<a([^>]*?)href="[^"]*"([^>]*)>Get a Free 15-Minute Consultation(?: ?(?:&rarr;|→))?</a>', r'<a\1href="/start/"\2>Learn More</a>'),
    (r'>Book a free consultation</a>', '>Get a confidential valuation</a>'),
    (r'href="/#lumber"', 'href="/building-products/lumber-distribution/"'),
    (r'href="/#millwork-cabinets"', 'href="/building-products/millwork-cabinets/"'),
    (r'href="/#specialty-distribution"', 'href="/specialty-distribution/"'),
    (r'href="/#heavy-building-materials"', 'href="/building-products/manufacturing/"'),
    (r'href="/#(?:exterior-building-products|installed-services)"', 'href="/building-products/"'),
    (r'href="/#contact"', 'href="/start/"'),
]


def fix_links(html):
    html = re.sub(r'href="/industries/([a-z-]+)/', lambda m: f'href="/{m.group(1)}/', html)
    for old, new in sorted(RETIRED.items(), key=lambda x: -len(x[0])):
        if old.rstrip("/") + "/" != new: html = html.replace(f'href="{old}/"', f'href="{new}"').replace(f'href="{old}/#', f'href="{new}#')
    html = re.sub(r'href="(?:https://(?:www\.)?drftadvisory\.com)?(/blog/[a-z0-9-]+)/?(#[^"]*)?"', lambda m: f'href="{post_url(m.group(1))}{m.group(2) or ""}"' if m.group(1) in MOVED_POSTS else m.group(0), html)
    for a, b in ALWAYS_FIXES + (LINK_FIXES if ABOUT_HIDDEN else []):
        html = re.sub(a, b, html, flags=re.I)
    return html


# DRFT style: no em dashes anywhere. Paired dashes become commas, a short label before a dash gets a colon, others a comma.
def _dash_sentence(sent):
    D = "\u2014"
    pieces = re.split(r"\s*" + D + r"\s*", sent)
    if len(pieces) == 1:
        return sent
    out = pieces[0]; k = 1
    while k < len(pieces):
        if k + 1 < len(pieces):                       # a pair: "A — B — C"
            inner, after = pieces[k], pieces[k + 1]
            out += (" (" + inner + ") " if "," in inner else ", " + inner + ", ") + after
            k += 2
        else:                                         # a single dash
            rest = pieces[k]
            out += (": " if rest.count(",") >= 2 else ", ") + rest
            k += 1
    out = re.sub(r"\(\s+", "(", out); out = re.sub(r"\s+\)", ")", out)
    out = re.sub(r"\)\s+([,.;:!?])", r")\1", out)
    out = re.sub(r",\s*([,.;:!?])", r"\1", out)
    return out


def _no_dash_text(t, start_of_block):
    t = t.replace("&mdash;", "\u2014").replace("&#8212;", "\u2014").replace("&#x2014;", "\u2014")
    if "\u2014" not in t:
        return t
    s0 = t.lstrip()
    if s0.startswith("\u2014"):                                     # attribution line, e.g. "— John Wooden"
        t = t[: len(t) - len(s0)] + s0[1:].lstrip()
    if start_of_block:
        m = re.match(r"^(\s*[^\u2014,.;:!?]{1,40}?)\s*\u2014\s*", t)
        if m and len(m.group(1).split()) <= 5 and t.count("\u2014") == 1 and not re.search(r"[.!?]", t[m.end():].rstrip()[:-1] or ""):
            return m.group(1) + ": " + t[m.end():]
    return "".join(_dash_sentence(x) for x in re.split(r"((?<=[.!?])\s+)", t))


CURLY = {"\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'", "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u201f": '"',
         "\u2013": "-", "&ndash;": "-", "&#8211;": "-", "\u2212": "-", "&minus;": "-", "\u00f7": "/",   # keyboard characters only
         "&lsquo;": "'", "&rsquo;": "'", "&ldquo;": '"', "&rdquo;": '"', "&#8216;": "'", "&#8217;": "'", "&#8220;": '"', "&#8221;": '"'}


def _straight(t, in_attr=False):
    for k, v in CURLY.items():
        if k in t:
            t = t.replace(k, "&quot;" if (in_attr and v == '"') else v)
    return t


def no_em_dash(html):
    """DRFT style on every page: no em dashes, and straight quotes only (no curly quotes). Text and attributes only, never scripts."""
    if not any(x in html for x in ("\u2014", "&mdash;", "&#8212;", *CURLY)):
        return html
    parts = re.split(r"(<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)", html, flags=re.S | re.I)
    prev_tag = ""
    for i, part in enumerate(parts):
        if not part:
            continue
        if part.startswith("<"):
            if not re.match(r"<(script|style)\b", part, re.I):
                parts[i] = re.sub(r'((?:content|alt|title|aria-label|placeholder)=")([^"]*)"', lambda m: m.group(1) + _straight(_no_dash_text(m.group(2), False), True) + '"', part)
            prev_tag = part
            continue
        block = bool(re.match(r"<(?:h[1-6]|p|li|div|td|th|summary|b|strong|span|dt|dd|figcaption|blockquote|title)\b", prev_tag, re.I))
        parts[i] = _straight(_no_dash_text(part, block))
    return "".join(parts)


# (Not used: spell_out was tried and reverted.) Spell out the less common abbreviations once per page (first use in paragraph or list text). Common ones (M&A, EBITDA, HVAC, CEO) stay as is.
SPELL_OUT = [
    ("PE", "private equity"), ("LOI", "letter of intent"), ("LOIs", "letters of intent"), ("QoE", "quality of earnings"),
    ("LBM", "lumber and building materials"), ("R&R", "repair and remodel"), ("MRO", "maintenance, repair and operations"),
    ("LTM", "last twelve months"), ("NDA", "nondisclosure agreement"), ("OEM", "original equipment manufacturer"),
    ("OEMs", "original equipment manufacturers"), ("OEC", "original equipment cost"), ("CPA", "certified public accountant"),
    ("NAHB", "National Association of Home Builders"), ("ARA", "American Rental Association"),
    ("NICET", "National Institute for Certification in Engineering Technologies"), ("ATRI", "American Transportation Research Institute"),
]


def spell_out(html):
    done = set(); low = html.lower()
    def fix_text(t):
        for ab, full in SPELL_OUT:
            if ab in done or full.lower() + " (" + ab.lower() + ")" in low:
                continue
            esc = re.escape(ab).replace("&", "&(?:amp;)?")
            for m in re.finditer(r"(?<![\w&;(-])" + esc + r"(?![\w&-])", t):
                before, after = t[:m.start()], t[m.end():]
                if re.match(r"\s+(Journal|Supply|Holdings|Inc|LLC)\b", after) or re.search(r"\b(US|U\.S\.)\s+$", before):
                    continue                                   # part of a name, e.g. LBM Journal, US LBM
                if before.count("(") > before.count(")"):
                    continue                                   # already inside parentheses
                word = full
                if re.search(r"(^|[.!?:]\s+)$", before) or (not before.strip() and t is not None):
                    word = word[0].upper() + word[1:]          # sentence start
                art = re.search(r"\b(an?|An?)\s+$", before)
                if art:
                    vowel = word[0].lower() in "aeiou"
                    new = ("an" if vowel else "a"); new = new.capitalize() if art.group(1)[0] == "A" else new
                    before = before[:art.start(1)] + new + before[art.end(1):]
                if re.search(r"\bunder\s+$", before) and ab == "NDA":
                    before = before + "a "
                t = before + word + " (" + m.group(0) + ")" + after
                done.add(ab); break
        return t
    def fix_block(m):
        parts = re.split(r"(<[^>]+>)", m.group(0))
        return "".join(x if x.startswith("<") else fix_text(x) for x in parts)
    body_at = html.find("<main") if "<main" in html else html.find("<body")
    head, body = html[:body_at], html[body_at:]
    body = re.sub(r"<(p|li)\b[^>]*>.*?</\1>", fix_block, body, flags=re.S)
    return head + body


# Expand about one in five contractions (every fifth one per page) in paragraph and list text, for a slightly more formal read.
CONTRACTIONS = {"don't": "do not", "doesn't": "does not", "didn't": "did not", "isn't": "is not", "aren't": "are not", "wasn't": "was not",
    "weren't": "were not", "won't": "will not", "can't": "cannot", "couldn't": "could not", "wouldn't": "would not", "shouldn't": "should not",
    "haven't": "have not", "hasn't": "has not", "hadn't": "had not", "it's": "it is", "that's": "that is", "there's": "there is",
    "here's": "here is", "what's": "what is", "you're": "you are", "we're": "we are", "they're": "they are", "i'm": "I am",
    "you'll": "you will", "we'll": "we will", "they'll": "they will", "it'll": "it will", "i'll": "I will", "you've": "you have",
    "we've": "we have", "they've": "they have", "i've": "I have", "you'd": "you would", "we'd": "we would", "i'd": "I would"}
_APOS = r"(?:'|&#x27;|&#39;)"
_CON_RE = re.compile(r"\b(" + "|".join(re.escape(k.split("'")[0]) + _APOS + re.escape(k.split("'")[1]) for k in sorted(CONTRACTIONS, key=len, reverse=True)) + r")\b", re.I)


def expand_contractions(html, share=5):
    """Expand about 1 in `share` contractions in paragraph and list text. The pick depends only on the sentence's own words, so rebuilds give the same result."""
    import zlib
    def fix_text(x):
        k = [0]
        def one(m):
            k[0] += 1
            if zlib.crc32(f"{x.strip()[:80]}|{k[0]}".encode()) % share:
                return m.group(0)
            w = m.group(0); full = CONTRACTIONS[re.sub(_APOS, "'", w).lower()]
            return full[0].upper() + full[1:] if w[0].isupper() else full
        return _CON_RE.sub(one, x)
    def fix_block(m):
        parts = re.split(r"(<[^>]+>)", m.group(0))
        return "".join(x if x.startswith("<") else fix_text(x) for x in parts)
    body_at = html.find("<body")
    return html[:body_at] + re.sub(r"<(p|li)\b[^>]*>.*?</\1>", fix_block, html[body_at:], flags=re.S)


TRACK_JS = ("<script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a||!window.fbq)return;"
            "var h=a.getAttribute('href');if(/calendly\\.com/.test(h))fbq('track','Contact',{method:'calendly'});"
            "else if(/^tel:/.test(h))fbq('track','Contact',{method:'phone'});else if(/^mailto:/.test(h))fbq('track','Contact',{method:'email'})},true);</script>")


def add_tracking(html, is_thanks=False):
    """Meta pixel (same pixel as deals.drftadvisory.com) on every page; Lead on the shared form thank-you page; Contact on booking, phone and email clicks."""
    if "fbevents.js" in html or "</head>" not in html:
        return html
    extra = "<script>fbq('track','Lead');</script>" if is_thanks else ""
    return html.replace("</head>", dp.PIXEL_TAG + TRACK_JS + extra + "\n</head>", 1)

UTM_JS = '<script src="/assets/js/utm.js" defer></script>'


def add_utm(html):
    """Campaign tags: assets/js/utm.js on every page, and hidden utm_* fields in every Netlify form that lacks them."""
    if "</body>" not in html:
        return html
    def form(m):
        f = m.group(0)
        if 'name="utm_source"' in f:
            return f
        return re.sub(r'(<input type="hidden" name="form-name" value="[^"]*">)',
                      r'\1<input type="hidden" name="utm_source"><input type="hidden" name="utm_campaign"><input type="hidden" name="utm_content">', f, count=1)
    html = re.sub(r"<form\b.*?</form>", form, html, flags=re.S)
    return html if UTM_JS in html else html.replace("</body>", UTM_JS + "\n</body>", 1)


def refresh_home_data(all_stats, all_deals):
    """Top strip (date, buyers, states) and the buyer lookup figures on the hand-written home page follow the tracker data."""
    grp = lambda d: (d.get("parent") or "").strip() or d["buyer"]
    buyers = len({grp(d) for _, ds in all_deals for d in ds})
    states = len({d["state"] for _, ds in all_deals for d in ds if d["state"] in dp.GRID})
    home = HERE / "index.html"; t = home.read_text()
    t = re.sub(r"(<b>DRFT Deal Tracker</b> &nbsp;Updated )[A-Z][a-z]+ \d+, \d{4}", lambda m: m.group(1) + UPDATED, t)
    t = re.sub(r"<span>\d+ active buyers</span>", f"<span>{buyers} active buyers</span>", t)
    t = re.sub(r"<span>\d+ states</span>", f"<span>{states} states</span>", t)
    by_slug = {ind[1]: s for ind, s in all_stats}
    lk = HERE / "assets" / "js" / "lookup.js"; js = lk.read_text()
    js = re.sub(r"updated [A-Z][a-z]+ \d+, \d{4}\.", f"updated {UPDATED}.", js, count=1)
    def row(m):
        slug = m.group(2); s = by_slug.get(slug)
        if not s: return m.group(0)
        if len(s["leaders"]) == 1 and s["top_n"] > 1: note = f"{s['leaders'][0]} made {s['top_n']} of {s['total']} deals."
        elif s["top_n"] <= 1: note = f"{s['buyers']} buyers across {s['states']} states."
        else: note = f"No buyer made more than {s['top_n']}; the field is wide open."
        return (f'{m.group(1)}deals: {s["total"]}, buyers: {s["buyers"]}, states: {s["states"]}, note: {json.dumps(note)}, url: T + "{slug}/" }}')
    js = re.sub(r'(\{ name: "[^"]+", )deals: \d+, buyers: \d+, states: \d+, note: "(?:[^"\\]|\\.)*", url: T \+ "([^"/]+)/" \}', lambda m: row(m) if True else None, js)
    lk.write_text(js)
    # first pill's figures are also baked into the page for no-JS visitors
    first = re.search(r'url: T \+ "([^"/]+)/"', js)
    if first and first.group(1) in by_slug:
        s0 = by_slug[first.group(1)]
        t = re.sub(r'(data-k="deals">)\d+', lambda m: m.group(1) + str(s0["total"]), t)
        t = re.sub(r'(data-k="buyers">)\d+', lambda m: m.group(1) + str(s0["buyers"]), t)
        t = re.sub(r'(data-k="states">)\d+', lambda m: m.group(1) + str(s0["states"]), t)
        n0 = re.search(r'note: ("(?:[^"\\]|\\.)*")', js)
        if n0: t = re.sub(r'(data-k="note">)[^<]*', lambda m: m.group(1) + html.escape(json.loads(n0.group(1)), quote=False), t)
    home.write_text(t)

def main():
    posts = dp.load_posts()
    D = json.loads((HERE / "content" / "airo.json").read_text())
    for key, pre in SEGMENTS.items():
        SEG_PAGES[key] = [(p["url"] + "/", (p.get("title") or p["url"].rsplit("/", 1)[-1].replace("-", " ").title()).split("|")[0].strip())
                          for p in D["pages"] if p.get("html") and p["url"].startswith(pre) and p["url"] + "/" != pre and p["url"] not in RETIRED
                          and p["url"][len(pre):].count("/") == 0]
    all_stats = []; all_deals = []
    for ind in dp.INDUSTRIES:
        deals, plats = dp.load(ind[0]); all_deals.append((ind, deals))
        s = dp.stats(deals, plats)
        all_stats.append((ind, s))
        d = HERE / ind[1]; d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(industry_page(ind, deals, plats, s, [p for p in posts if p["ind"][0] == ind[0]]))
        print(f"{ind[2]}: {s['total']} deals, {s['buyers']} buyers, {s['states']} states")
    (HERE / "industries" / "index.html").write_text(hub(all_stats))
    (HERE / "thanks").mkdir(exist_ok=True); (HERE / "thanks" / "index.html").write_text(thanks())
    build_content({i[0]: st for i, st in all_stats})
    build_extra(all_stats, all_deals, posts)
    import videos
    for rel, items in videos.PLACEMENTS.items():
        f = HERE / rel; t = f.read_text()
        for heading, where, block in items:
            t, ok = videos.place(t, heading, block, where)
            if not ok: print("VIDEO SPOT NOT FOUND:", rel, heading)
        for heading, vid, title, short, cap, through in videos.SIDE.get(rel, []):
            t, ok = videos.side(t, heading, vid, title, short, cap, through)
            if not ok: print("VIDEO SPOT NOT FOUND:", rel, heading)
        if rel == "exit-readiness/index.html":
            card = "can protect your price.</p></div>"
            t = t.replace(card, 'can protect your price.</p><p><a class="link" href="#concentration">&#9654; Watch: Your biggest customer could cost you</a></p></div>', 1)
        f.write_text(t.replace("</body>", '<script src="/assets/js/video.js" defer></script>\n</body>', 1))
    about = HERE / "about" / "index.html"; t = about.read_text()
    fig = '<figure><img src="/assets/img/chris-mahder-headshot.jpg" loading="lazy" alt="Chris Mahder, Managing Partner at DRFT Advisory"></figure>'
    if fig in t:
        vid = videos.player(*videos.INTRO, short=True)
        t = t.replace(fig, f'<div class="vabout">{fig}<div>{vid}<div class="vabout-cap">&#9654; Meet Chris Mahder</div></div></div>', 1)
        about.write_text(t.replace("</body>", '<script src="/assets/js/video.js" defer></script>\n</body>', 1))
    else: print("VIDEO SPOT NOT FOUND: about headshot")
    for f in HERE.rglob("*.html"):
        t = f.read_text()
        if 'href="/resources/' in t: f.write_text(t.replace('href="/resources/thanks/"', f'href="{RESOURCES}/thanks/"').replace('href="/resources/"', f'href="{RESOURCES}/"'))
    # keep the hand-written home page's deal count in step with the tracker data
    total = sum(s["total"] for _, s in all_stats); home = HERE / "index.html"
    h = re.sub(r"\d+ deals tracked in " + str(YEAR), f"{total} deals tracked in {YEAR}", home.read_text())
    home.write_text(re.sub(r"\d+ Deals Tracked In " + str(YEAR), f"{total} Deals Tracked In {YEAR}", h))
    refresh_home_data(all_stats, all_deals)
    for sp in ("sell-side-advisory", "lp/sell"):
        f = HERE / sp / "index.html"
        if f.exists() and 'id="process"' not in f.read_text():
            f.write_text(re.sub(r'<section class="([^"]*)">(<div class="wrap"><div class="prose"><h2 class="h3">The Process, With Timelines)',
                                r'<section class="\1" id="process">\2', f.read_text(), count=1))
    st = HERE / "start" / "index.html"
    st_t = re.sub(r"\d+ deals (tracked|announced) in " + str(YEAR), lambda m: f"{total} deals {m.group(1)} in {YEAR}", st.read_text())
    st.write_text(re.sub(r"<b>\d+</b>deals tracked in " + str(YEAR), f"<b>{total}</b>deals tracked in {YEAR}", st_t))
    for f in HERE.rglob("*.html"):
        if ".git" in f.parts or f.parts[-2:] == ("start", "index.html"):
            continue
        t = f.read_text()
        if "calendly.com" in t:
            f.write_text(calendly_to_start(t))
    for f in HERE.rglob("*.html"):
        if ".git" in f.parts or "content" in f.parts:
            continue
        t = f.read_text(); thanks_pg = f.parts[-2:] == ("thanks", "index.html")
        if thanks_pg:  # no Exit Readiness pop-up right after someone submits a form
            t = re.sub(r'<script src="/assets/js/popup\.js"[^>]*></script>\n?', "", t)
        t2 = add_utm(add_tracking(expand_contractions(no_em_dash(fix_links(t))), thanks_pg))
        t2 = contact.apply(t2, contact.page_path(f))
        if t2 != t: f.write_text(t2)
    print("sitemap urls", write_sitemap())
    print("total", sum(s["total"] for _, s in all_stats))


if __name__ == "__main__":
    main()
