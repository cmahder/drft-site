"""Build the industry pages for the DRFT Advisory preview site from the deal tracker data.

Usage: python3 build.py <path to drft-deal-pages clone> <as_of YYYY-MM-DD>
Reads the tracker CSVs and write-ups in the drft-deal-pages repo (through its build_site.py helpers)
and writes industries/index.html, industries/<slug>/index.html and thanks/index.html here.
The home page (index.html) is hand-written and is not touched.
"""
import datetime, html, importlib.util, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path(sys.argv[1]).resolve()
AS_OF = sys.argv[2]
_argv = sys.argv; sys.argv = ["build_site.py", AS_OF]
spec = importlib.util.spec_from_file_location("deal_pages", SRC / "build_site.py")
dp = importlib.util.module_from_spec(spec); spec.loader.exec_module(dp)
sys.argv = _argv

e = lambda s: html.escape(str(s or ""), quote=True)
TRACKER = "https://deals.drftadvisory.com"
MAIN = "https://drftadvisory.com"
BOOK = dp.BOOK
YEAR = dp.AS_OF.year
UPDATED = dp.AS_OF.strftime("%B %-d, %Y")
GROUPS = [
    ("Building Products", ["bp-dist", "bp-mfg"]),
    ("Home And Trade Services", ["hvac", "plumbing", "electrical", "pest", "pool", "garage"]),
    ("Commercial And Site Services", ["fls", "landscape", "waste", "cleaning", "rental", "diesel"]),
    ("Specialty Distribution", ["spec-dist", "food"]),
]
BY_KEY = {i[0]: i for i in dp.INDUSTRIES}
GROUP_OF = {k: g for g, ks in GROUPS for k in ks}
STEPS = [("01", "Free Consultation And Valuation", "2&ndash;4 weeks"), ("02", "Preparation And Marketing Materials", "4&ndash;6 weeks"),
         ("03", "Buyer Outreach And Negotiation", "6&ndash;12 weeks"), ("04", "Due Diligence And Close", "About 3 months from signed LOI")]
CAVEATS = {"diesel": "<b>This is a floor, not a ceiling.</b> These are announced deals only. Most diesel and fleet repair shop sales are small, private and never announced, so the real number is likely much higher."}


def page(title, desc, body, path):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="/assets/css/site.css">
</head>
<body>
<div class="preview-flag">Preview build. Not the live DRFT Advisory site.</div>
<header class="site-header light">
  <div class="wrap">
    <a href="/" aria-label="DRFT Advisory home"><img src="/assets/img/drft-logo.png" alt="DRFT Advisory" width="222" height="32"></a>
    <nav class="nav" aria-label="Main">
      <a href="{MAIN}/sell-side-advisory">Sell Your Business</a>
      <a href="/industries/" aria-current="page"><b>Industries</b></a>
      <a href="{TRACKER}/">Deal Tracker</a>
      <a href="{MAIN}/blog">Insights</a>
      <a href="{MAIN}/about">About</a>
      <a class="btn" href="{BOOK}">Book A Call</a>
    </nav>
  </div>
</header>
{body}
<footer class="site-footer on-navy">
  <div class="wrap">
    <div class="cols">
      <div class="brand">
        <img src="/assets/img/drft-logo-white.png" alt="DRFT Advisory" width="222" height="32">
        <div style="color:rgba(255,255,255,.85);max-width:340px">M&amp;A advisory for owners of industrial and service businesses.</div>
        <div><a href="tel:6155415243">(615) 541-5243</a> &middot; <a href="mailto:chris@drftadvisory.com">chris@drftadvisory.com</a></div>
      </div>
      <div class="col"><b>Sell Your Business</b><a href="{MAIN}/sell-side-advisory">Sell-Side Advisory</a><a href="https://forms.drftadvisory.com/exit-readiness">Exit Readiness</a><a href="{MAIN}/business-valuation">Confidential Valuation</a></div>
      <div class="col"><b>Industries</b>{"".join(f'<a href="/industries/#{slugify(g)}">{g}</a>' for g, _ in GROUPS)}</div>
      <div class="col"><b>Insights</b><a href="{TRACKER}/">Deal Tracker</a><a href="{TRACKER}/">Deal Write-Ups</a><a href="{MAIN}/industry-maps">Industry Maps</a></div>
      <div class="col"><b>About</b><a href="{MAIN}/about">DRFT Advisory</a><a href="{MAIN}/chris-mahder">Chris Mahder</a><a href="https://www.linkedin.com/in/christopher-mahder-18b94654/">LinkedIn</a></div>
    </div>
    <div class="legal">&copy; {YEAR} DRFT Biz Advisory LLC. All rights reserved. Not investment, legal or tax advice. Deal data updated {UPDATED}; deals are US acquisitions announced in {YEAR}, from company press releases and trade press.</div>
  </div>
</footer>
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
    take = lambda p: f' <a class="takelink" href="{TRACKER}{p["url"]}">Read our take &rarr;</a>' if p else ""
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
            f'<a class="post" href="{TRACKER}{p["url"]}"><span class="d"><b>{datetime.date.fromisoformat(p["date"]).strftime("%d")}</b><span>{datetime.date.fromisoformat(p["date"]).strftime("%b")}</span></span>'
            f'<span class="b"><b>{e(p["title"])}</b><span>{e(p["summary"])}</span></span><span class="arrow" aria-hidden="true">&rarr;</span></a>' for p in posts[:4])
        posts_html = f'<section class="section" style="padding-top:0"><div class="wrap"><h2 class="h3">{e(name)} Deal Write-Ups</h2><div class="posts">{items}</div></div></section>'
    body = f"""<section class="page-hero">
  <div class="wrap">
    <div class="crumbs"><a href="/industries/">Industries</a> &nbsp;/&nbsp; <a href="/industries/#{slugify(group)}">{group}</a> &nbsp;/&nbsp; {e(name)}</div>
    <div class="eyebrow">{e(name)} &middot; {YEAR} Buyer Landscape</div>
    <h1>Selling {article(name)} {e(name)} Business</h1>
    <p class="lead" style="max-width:720px">Private equity platforms and strategic buyers announced {s['total']} US {e(noun)} acquisitions so far this year. {e(lead)}</p>
    {caveat}
    <div class="actions"><a class="btn" href="#buyer-list">Get The Buyers Active In Your State</a><a class="btn btn-ghost" href="{BOOK}">Book A Call</a></div>
  </div>
</section>
<section class="band on-navy"><div class="wrap"><div class="stats">
  <div><b>{s['total']}</b>Deals announced in {YEAR}</div><div><b>{s['buyers']}</b>Active buyers</div><div><b>{s['states']}</b>States with a deal</div><div><b>{len(s['window'])}</b>Platforms in the 4&ndash;6 year exit window</div>
</div></div></section>
<section class="section"><div class="wrap two">
  <div><h2 class="h3">Most Active Buyers</h2><p class="lead" style="font-size:16px">Ranked by {YEAR} deals, with who owns them.</p>
  <div class="scroll"><table><thead><tr><th>Buyer</th><th>Owner</th><th class="num">Deals</th></tr></thead><tbody>{rows}</tbody></table></div></div>
  {where}
</div></section>
<section class="section on-navy"><div class="wrap two">
  <div><h2 class="h3" style="color:#fff">How DRFT Runs A Sale</h2><p class="lead">One advisor on your deal from the first call to closing. You see every offer, and we coordinate with your attorney and accountant.</p>
  <div><a class="btn" href="{MAIN}/sell-side-advisory">How We Work</a></div></div>
  <div><div class="minis">{steps}</div></div>
</div></section>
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
<section class="section on-navy" id="buyer-list"><div class="wrap" style="display:flex;flex-direction:column;gap:20px">
  <h2 class="h2">Get The Buyers Active In Your State</h2>
  <p class="lead" style="max-width:760px">Tell us your state and we'll send the {e(noun)} buyers that have bought near you, who owns them, and how long they've held. Free, from an M&amp;A advisor who has closed 40+ deals.</p>
  {lead_form(name, slug)}
  <a href="{BOOK}"><b>Or book a 20-minute call with Chris &rarr;</b></a>
</div></section>"""
    title = f"Selling {article(name)} {name} Business: Who Is Buying in {YEAR} | DRFT Advisory"
    desc = f"{s['total']} US {noun} acquisitions in {YEAR}: the most active buyers, {'what they are buying' if s['by_cat'] else 'where they are buying'}, and which PE platforms are in their exit window."
    return page(title, desc, body, f"/industries/{slug}/")


def hub(all_stats):
    total = sum(s["total"] for _, s in all_stats)
    sections = ""
    for g, keys in GROUPS:
        cards = ""
        for k in keys:
            if k not in BY_KEY: continue
            ind = BY_KEY[k]; s = next(s for i, s in all_stats if i[0] == k)
            cards += (f'<a class="icard" href="/industries/{ind[1]}/"><b>{e(ind[2])}</b><span class="nums"><span><b>{s["total"]}</b>deals</span><span><b>{s["buyers"]}</b>buyers</span><span><b>{s["states"]}</b>states</span></span>'
                      f'<span class="take">{e(dp.takeaway(s))}</span><span class="go">See who is buying &rarr;</span></a>')
        sections += f'<div id="{slugify(g)}" style="scroll-margin-top:24px"><h2 class="h3" style="margin-bottom:20px">{g}</h2><div class="icards">{cards}</div></div>'
    body = f"""<section class="page-hero"><div class="wrap">
    <div class="eyebrow">Industries &middot; {YEAR} Buyer Landscape</div>
    <h1>Who Is Buying Businesses Like Yours?</h1>
    <p class="lead" style="max-width:720px">Pick your industry to see the most active buyers, where or what they are buying, how long their owners have held them, and the latest deals.</p>
  </div></section>
<section class="band on-navy"><div class="wrap"><div class="stats">
  <div><b>{total}</b>Deals tracked in {YEAR}</div><div><b>{len(all_stats)}</b>Industries</div><div><b>{len(GROUPS)}</b>Industry groups</div><div><b>{dp.AS_OF.strftime("%b %-d")}</b>Last updated</div>
</div></div></section>
<section class="section"><div class="wrap" style="display:flex;flex-direction:column;gap:64px">{sections}</div></section>
<section class="cta on-navy"><div class="wrap">
  <div style="flex:1 1 520px"><h2>Start The Conversation.</h2><p class="lead" style="margin-top:16px">Free, confidential and no obligation.</p></div>
  <div class="side"><a class="btn" href="{BOOK}">Get A Free 15-Minute Consultation</a><div style="font-size:17px">Or call or text Chris: <a href="tel:6155415243"><b>(615) 541-5243</b></a></div></div>
</div></section>"""
    return page(f"Industries: Who Is Buying in {YEAR} | DRFT Advisory", f"{total} US acquisitions tracked across {len(all_stats)} industrial and service industries in {YEAR}.", body, "/industries/")


def thanks():
    body = f"""<section class="page-hero"><div class="wrap"><div class="eyebrow">Request Received</div><h1>Thanks. Your Buyer List Is On Its Way.</h1>
<p class="lead" style="max-width:720px">Chris will send the buyers active in your state within one business day. If you would rather talk it through, book a 20-minute call.</p>
<div class="actions"><a class="btn" href="{BOOK}">Book A Call</a><a class="btn btn-ghost" href="/industries/">Back To Industries</a></div></div></section>"""
    return page("Thanks | DRFT Advisory", "Your buyer list request was received.", body, "/thanks/")


def main():
    posts = dp.load_posts()
    all_stats = []
    for ind in dp.INDUSTRIES:
        deals, plats = dp.load(ind[0])
        s = dp.stats(deals, plats)
        all_stats.append((ind, s))
        d = HERE / "industries" / ind[1]; d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(industry_page(ind, deals, plats, s, [p for p in posts if p["ind"][0] == ind[0]]))
        print(f"{ind[2]}: {s['total']} deals, {s['buyers']} buyers, {s['states']} states")
    (HERE / "industries" / "index.html").write_text(hub(all_stats))
    (HERE / "thanks").mkdir(exist_ok=True); (HERE / "thanks" / "index.html").write_text(thanks())
    print("total", sum(s["total"] for _, s in all_stats))


if __name__ == "__main__":
    main()
