"""Exit Readiness Scorecard as a Netlify form.

Two steps. start_form() asks who they are and posts as "exit-readiness-start"
(assets/js/start-form.js); the ad page /lp/exit-readiness/ uses the same fields.
Then the scoring questions post as "exit-readiness-scorecard" with the score.
Each choice is (label, points). Points of None mean the question is not scored.
"""
from html import escape as e

BOOK = "/start/"

# Same industries as the valuation form, plus Other.
INDUSTRIES = ["Building products distribution", "Building products manufacturing", "Diesel and fleet repair", "Equipment rental", "Fire safety",
              "Heavy materials (aggregates, cement, ready-mix, asphalt)", "HVAC, plumbing and electrical", "Landscaping", "Pest control",
              "Specialty distribution", "Other"]
# (step title, [(field name, question, help text, [(choice, points)])])
STEPS = [
    ("Financials And Revenue", [
        ("financials", "How are your financial statements prepared?", "",
         [("CPA-reviewed or audited for 3+ years, and they match my tax returns", 10), ("Prepared in-house, or they don't cleanly match my tax returns", 5),
          ("Mainly just tax returns / Not sure", 0)]),
        ("trend", "Over the last 3 years, your sales and profit have been...", "",
         [("Growing", 10), ("Roughly flat", 5), ("Declining, or up and down", 0)]),
        ("recurring_revenue", "What share of your revenue repeats every year?", "Contracts, regular customers, service agreements.",
         [("Over 50%", 10), ("20% to 50%", 5), ("Under 20% / Don't know", 0)]),
    ]),
    ("Customers And Suppliers", [
        ("largest_customer", "How much of your revenue comes from your largest customer?", "",
         [("Under 10%", 10), ("10% to 25%", 5), ("Over 25%", 0)]),
        ("supplier_dependence", "How dependent are you on your key suppliers or product lines?", "",
         [("Diversified, and the lines would stay with the business after a sale", 10), ("Somewhat dependent, or not sure they'd stay", 5),
          ("Heavily reliant on one supplier or line", 0)]),
    ]),
    ("Team And Operations", [
        # Scored together with stay_after_sale: see RUN_STAY below.
        ("run_without_owner", "Could the business run for a month without you?", "",
         [("Yes, customers wouldn't notice", None), ("Yes, with a few calls from me", None), ("No", None)]),
        ("day_to_day", "Who runs day-to-day operations?", "",
         [("A general manager or leadership team", 10), ("A few key people, with me involved", 5), ("Mostly me", 0)]),
        ("stay_after_sale", "Would you be willing to stay on after a sale?", "Most buyers ask the owner to help with the transition for a period after closing.",
         [("Yes, for a year or more if needed", None), ("Yes, for a short transition (up to 6 months)", None), ("No, I want to step away at closing", None),
          ("Not sure yet", None)]),
        ("processes", "How are your processes and systems?", "",
         [("Written down and run on solid software", 10), ("Some are documented", 5), ("Mostly in people's heads", 0)]),
    ]),
    ("Legal And Personal", [
        ("legal", "Licenses, leases, contracts and legal matters are...", "",
         [("All current, documented and clean", 10), ("Mostly fine, a few loose ends", 5), ("There are open issues", 0)]),
        ("owner_alignment", "Do all owners agree on selling and timing?", "",
         [("Yes, and I know what I need from a sale", 10), ("Somewhat, or we haven't fully discussed it", 5), ("No, or there are disagreements", 0)]),
    ]),
]

# Points for "run without you" (row) by "stay on after a sale" (column), in the order the choices are listed above.
RUN_STAY = [[10, 10, 10, 10], [10, 8, 5, 6], [7, 4, 0, 2]]

BANDS = [(80, "Ready", "Your business should hold up well in front of buyers. Next steps: get a current valuation, think about timing, and consider a quality of earnings report before going to market."),
         (60, "Nearly ready", "You're close, but a few gaps could lower your price or slow a deal. Start with your weakest area. Most owners in this range are 6 to 18 months from being market-ready."),
         (40, "Work to do", "Buyers would likely discount for risk or ask for an earnout. Focus on clean financials and building a team that runs the business without you. Plan on 1 to 3 years of preparation for the best outcome."),
         (0, "Early stage", "Selling today would likely leave money on the table. Start with clean, accountant-prepared financials and a plan to reduce how much the business depends on you.")]

FORM = "exit-readiness-scorecard"


def _question(name, q, help_text, choices):
    opts = "".join(f'<label class="sc-opt"><input type="radio" name="{name}" value="{e(c)}" required'
                   f'{"" if p is None else f" data-p={p}"}><span>{e(c)}</span></label>' for c, p in choices)
    return f'<fieldset class="sc-q"><legend>{e(q)}</legend>{f"<p class=sc-help>{e(help_text)}</p>" if help_text else ""}<div class="sc-opts">{opts}</div></fieldset>'


def start_form(name, button, next_url="/exit-readiness/#program"):
    """The shared first step. Name, email, industry and website only. Chris screens leads by hand, so nobody is turned away."""
    hidden = "".join(f'<input type="hidden" name="{n}">' for n in ("utm_source", "utm_campaign", "utm_content"))
    opts = lambda xs: "".join(f"<option>{e(x)}</option>" for x in xs)
    return f"""<form class="vf" name="{name}" method="POST" data-netlify="true" netlify-honeypot="company_url" action="/thanks/" data-start="{next_url}" novalidate>
<input type="hidden" name="form-name" value="{name}">{hidden}
<p class="hp"><label>Leave this empty <input name="company_url" tabindex="-1" autocomplete="off"></label></p>
<div class="row"><label>Full name<input name="name" required autocomplete="name"></label><label>Email<input type="email" name="email" required autocomplete="email" placeholder="you@company.com"></label></div>
<label>Industry<select name="industry" required><option value="">Choose one</option>{opts(INDUSTRIES)}</select></label>
<label>Company website <span>No website? Your company name is fine.</span><input name="website" required autocomplete="url" autocapitalize="none" placeholder="yourcompany.com"></label>
<p class="err" role="alert"></p>
<button class="btn" type="submit">{e(button)}</button>
<p class="note" style="margin:0">Your answers go to DRFT Advisory only. <a href="/privacy/">Privacy Policy</a>.</p>
</form>"""


BYLINE = """<div class="byline"><img src="/assets/img/chris-mahder-headshot.jpg" alt="Chris Mahder" width="72" height="72"><div><b>You work directly with Chris Mahder</b><span>40+ M&amp;A transactions closed, $10Bn+ in deal value</span></div></div>"""


def _deal(logo, name, line):
    return f'<div class="pf-deal"><img src="/assets/img/deals/{logo}.webp" alt="{e(name)}" loading="lazy"><b>{e(name)}</b><span>{line}</span></div>'


def trust_section(photo=True):
    """Who Chris is, the repeat-client story and a few closed deals. Used on /exit-readiness/ and /lp/exit-readiness/. Facts match /start/.
    photo=False on the ad page, where the byline at the top already shows him."""
    pic = '<img class="pf-photo" src="/assets/img/chris-mahder-headshot.jpg" alt="Chris Mahder, Managing Partner at DRFT Advisory" loading="lazy">' if photo else ""
    deals = "".join(_deal(*d) for d in (
        ("cornerstone", "Cornerstone Building Brands", "Buy-side, 2022. $5.8Bn"),
        ("diversitech", "DiversiTech", "Sell-side, 2021. $2.2Bn"),
        ("barrette", "Barrette Outdoor Living", "Sell-side, 2022. $1.9Bn"),
        ("maxwell-septic", "Maxwell Septic", "Buy-side, 2024")))
    return f"""<section class="section tight proof" id="who"><div class="wrap">
<div class="pf-top">{pic}
<div class="pf-bio"><div class="eyebrow">Who You'll Work With</div><h2 class="h3">He Has Been The Buyer</h2>
<p>Before founding DRFT, Chris Mahder was VP of M&amp;A at FusionSite, where he bought businesses from owners like you. Before that, he was an investment banker. He knows what buyers look for because he was the one looking.</p>
<div class="pf-nums"><div><b>40+</b>M&amp;A transactions closed</div><div><b>$10Bn+</b>in deal value</div></div></div>
<div class="pf-story"><div class="eyebrow">Repeat Client</div><h3 class="h3">He Bought Their Company. Then They Hired Him.</h3>
<p>In 2024, Chris led the purchase of Maxwell Septic for FusionSite. When its owners decided to sell their diesel repair shop, Sumner County Truck &amp; Trailer Repair, they hired Chris to sell it. Gritworks Diesel Repair acquired it in 2026.</p></div></div>
<div class="pf-deals">{deals}</div>
<p class="note">A selection of closed deals. Includes transactions completed at prior firms.</p>
</div></section>"""


def program_section():
    """The program, its form and the scorecard, all on /exit-readiness/. The old scorecard page and the deals-site program page redirect here."""
    return f"""<section class="section tight" id="program"><div class="wrap two" id="sc-start" style="align-items:flex-start"><div><h2 class="h3">Two Ways To Get Exit Ready</h2>
<p class="lead" style="font-size:18px">Work with your M&amp;A advisor before you hire one. Start with one session or spend six months working with DRFT on your business, then decide whether to move forward with a sale.</p>
<div class="program"><div style="flex:1 1 100%"><h3 class="h3" style="font-size:22px;margin:0 0 10px">One Strategy Session</h3><div class="price">$1,500</div><div style="font-size:17px">one time</div></div>
<ul style="flex:1 1 260px"><li>You send me your financials and I review them before we meet.</li><li>We spend 90 minutes, one-on-one, on what a buyer would question and what to do about it.</li><li>You get a short written recap with a value range, the top buyer concerns and your next three moves.</li></ul></div>
<div class="program"><div style="flex:1 1 100%"><h3 class="h3" style="font-size:22px;margin:0 0 10px">Six-Month Program</h3><div class="price">$500</div><div style="font-size:17px">per month, for six months</div></div>
<ul style="flex:1 1 260px"><li>Call, text, or email me anytime about what is going on in the business.</li><li>You send me your numbers each month.</li><li>At month end, we sit down and go through the results the way a buyer would.</li></ul></div>
<p style="margin:0">If you later sell with DRFT, the fees are credited against our success fee.</p></div>
<div><div class="program" style="display:block"><h2 class="h3" style="margin-bottom:6px">Get Started</h2><p style="margin:0 0 16px">Not sure which one fits? Tell us who you are and Chris will reply within one business day.</p>{start_form("exit-readiness-start", "Send")}</div></div></div>
{sections()}"""


def sections():
    total = len(STEPS)
    steps = []
    for i, (title, qs) in enumerate(STEPS):
        back = '<button class="btn btn-ghost" type="button" data-back>Back</button>' if i else ""
        fwd = '<button class="btn" type="button" data-next>Next</button>' if i < total - 1 else '<button class="btn" type="submit">See My Score</button>'
        steps.append(f'<section class="sc-step" data-step{"" if i == 0 else " hidden"}><p class="sc-count">Step {i + 1} of {total}</p><h2 class="h3">{e(title)}</h2>'
                     f'{"".join(_question(*q) for q in qs)}<div class="sc-nav">{back}{fwd}</div></section>')
    hidden = "".join(f'<input type="hidden" name="{n}">' for n in (
        "first_name", "last_name", "email", "industry", "website",
        "score", "band", "utm_source", "utm_campaign", "utm_content"))
    bands = "".join(f'<template data-band="{lo}" data-name="{e(n)}">{e(m)}</template>' for lo, n, m in BANDS)
    return f"""<div class="wrap narrow">
<form class="sc" id="scorecard" hidden name="{FORM}" method="POST" data-netlify="true" netlify-honeypot="company_url" action="/thanks/" data-run-stay="{e(str(RUN_STAY))}" novalidate>
<input type="hidden" name="form-name" value="{FORM}">{hidden}
<p class="hp"><label>Leave this empty <input name="company_url" tabindex="-1" autocomplete="off"></label></p>
<p class="lead" id="sc-hello" style="font-size:18px;margin:0 0 20px"></p>
<div class="sc-bar" aria-hidden="true"><i></i></div>
{"".join(steps)}
<p class="sc-error" role="alert" hidden>Please answer each question on this step.</p>
</form>
{bands}
<div class="sc-result" id="sc-result" hidden tabindex="-1">
<div class="eyebrow">Your Exit Readiness Score</div>
<div class="sc-score"><b id="sc-num">0</b><span>/ 100</span></div>
<h2 class="h3" id="sc-band"></h2><p class="lead" id="sc-msg" style="font-size:18px"></p>
<div class="sc-video"><iframe src="https://www.youtube-nocookie.com/embed/nxAN681X_o8" title="A message from Chris Mahder" loading="lazy" allow="accelerometer; encrypted-media; picture-in-picture" allowfullscreen></iframe></div>
<h3 class="h3" style="font-size:22px">Want A Second Opinion?</h3>
<p>Want help raising your score? You can start with one strategy session for $1,500, or work with Chris for six months at $500 per month. The fees are credited if you later sell with DRFT.</p>
<p>The first conversation is a free, confidential Exit Readiness Review. We'll look at your business the way a buyer would, give you a high-level value range, and show you what would raise it. No obligation.</p>
<p><a class="btn" href="{BOOK}">Learn More</a></p>
<p>Or call Chris Mahder at <a href="tel:6155415243">(615) 541-5243</a>.</p>
<p class="sc-help">This scorecard is a general self-assessment and is not a valuation, or tax, legal or financial advice.</p>
</div>
</div></section>
<script src="/assets/js/scorecard.js" defer></script><script src="/assets/js/start-form.js" defer></script>"""
