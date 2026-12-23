"""Sitewide contact options: "Ask Chris a Question" beside "Schedule a Call".

build.py runs apply() on every page as its last content step. It can also be run by itself, without
the tracker data, to refresh the committed pages after an edit here:  python3 contact.py

Behavior (opening the form, the floating bar, sending) is in assets/js/ask.js; styles are at the end of site.css.
Safe to run more than once.
"""
import html as _h
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
BOOK = "https://calendly.com/chris-drftadvisory/drft-intro"  # the one booking link: a 15-minute call

# Same names, in the same order, as the 16 tracker industries (dp.INDUSTRIES), plus Other.
INDUSTRIES = [("fire-life-safety", "Fire & Life Safety"), ("hvac", "HVAC"), ("plumbing", "Plumbing"), ("electrical", "Electrical Services"),
              ("equipment-rental", "Equipment Rental"), ("diesel-fleet-repair", "Diesel & Fleet Repair"),
              ("building-products-distribution", "Building Products Distribution"), ("building-products-manufacturing", "Building Products Manufacturing"),
              ("specialty-distribution", "Specialty Distribution"), ("commercial-landscaping", "Commercial Landscaping"), ("solid-waste", "Solid Waste"),
              ("pest-control", "Pest Control"), ("pool-service", "Pool Service"), ("garage-door-service", "Garage Door Service"),
              ("commercial-cleaning", "Commercial Cleaning"), ("foodservice-distribution", "Foodservice Distribution")]
SLUGS = {s for s, _ in INDUSTRIES}
PLACEHOLDER = "What might my business be worth?"
MENU_BTN = '<button type="button" class="menu-btn" aria-label="Menu" aria-expanded="false" aria-controls="menu"><span></span></button>'


def ask(ghost=False):
    # Without JavaScript the link still lands on the form on /start/.
    return f'<a class="btn{" btn-ghost" if ghost else ""}" href="/start/#ask" data-ask>Ask Chris a Question</a>'


def book(ghost=True):
    return f'<a class="btn{" btn-ghost" if ghost else ""}" href="{BOOK}" data-book>Schedule a Call</a>'


def pair(where, cls="actions"):
    return f'<div class="{cls}" data-pair="{where}">{ask()}{book()}</div>'


def ask_form(path):
    opts = "".join(f"<option>{_h.escape(n)}</option>" for _, n in INDUSTRIES)
    return f"""<!--ask--><div class="ask" id="ask" role="region" aria-labelledby="ask-h" hidden>
<button type="button" class="ask-x" aria-label="Close the question form">&times;</button>
<form class="form stack" name="ask-chris" method="POST" data-netlify="true" netlify-honeypot="company_url" action="/thanks/">
<input type="hidden" name="form-name" value="ask-chris"><input type="hidden" name="utm_source"><input type="hidden" name="utm_campaign"><input type="hidden" name="utm_content"><input type="hidden" name="page" value="{path}"><input type="hidden" name="placement"><input type="hidden" name="subject" value="New question from drftadvisory.com">
<div class="ask-top"><b class="ask-h" id="ask-h" tabindex="-1">Ask Chris a Question</b><span>Chris replies personally by email.</span></div>
<p class="hp"><label>Leave this empty <input name="company_url" tabindex="-1" autocomplete="off"></label></p>
<div class="field"><label for="ask-name">First name</label><input id="ask-name" name="first_name" required autocomplete="given-name"></div>
<div class="field"><label for="ask-email">Email</label><input id="ask-email" type="email" name="email" required autocomplete="email"></div>
<div class="field wide"><label for="ask-ind">Industry</label><select id="ask-ind" name="industry" required><option value="">Choose one</option>{opts}<option>Other</option></select></div>
<div class="field wide"><label for="ask-msg">What's on your mind?</label><textarea id="ask-msg" name="question" rows="4" required placeholder="{PLACEHOLDER}"></textarea></div>
<p class="ask-err" role="alert"></p>
<button class="btn" type="submit">Send My Question</button>
<p class="note">Confidential. No obligation. I'll respond personally by email.</p>
</form></div><!--/ask-->"""


START_BTN = r'<a class="btn"(?: style="[^"]*")? href="/start/">Learn More</a>'


def apply(t, path):
    """Return page html with the contact options in place. path is the page's address, e.g. /hvac/."""
    if '<nav class="nav"' not in t:  # ad landing pages have no menu and keep their single form
        return t
    sub = lambda pat, rep, s, n=0: re.sub(pat, lambda m: rep(m) if callable(rep) else rep, s, count=n, flags=re.S)

    # menu
    t = sub(r'<a class="btn" href="[^"]*">[^<]*</a>(\s*</nav>)', lambda m: pair("nav", "nav-pair") + m.group(1), t, 1)
    # phone menu button (hidden on desktop)
    if 'class="menu-btn"' not in t:
        t = t.replace('<nav class="nav"', MENU_BTN + '<nav class="nav" id="menu"', 1)
    # closing calls to action
    t = sub(r'<div class="side">(\s*)' + START_BTN, lambda m: '<div class="side">' + m.group(1) + pair("page-end", "side-pair"), t)

    if path == "/":
        t = sub(r'<div class="actions">\s*' + START_BTN + r'\s*(<a class="hero-link".*?</a>)\s*</div>', lambda m: pair("hero") + "\n        <p>" + m.group(1) + "</p>", t, 1)
    elif path.startswith("/blog/") and path != "/blog/":
        t = sub(r'(<div class="callout on-navy"><div>.*?</div>)' + START_BTN + "</div>", lambda m: m.group(1).replace("Get a read on what businesses like yours are trading for.", "Ask a question by email, or set up a 15-minute call.") + pair("post-end") + "</div>", t, 1)
    elif path.strip("/") in SLUGS:
        # The page's own buttons become the text links under the pair, so there are never four buttons in the hero.
        def hero(m):
            links = re.findall(r'<a class="btn[^"]*" href="([^"]*)">(.*?)</a>', m.group(1))
            has_row = bool(m.group(2))
            short = {"Get The Buyers Active In Your State": "Get the buyers active in your state", "Thinking About Selling? See How It Works": "See how a sale works", "Not Selling Yet? Start Here": "Not selling yet? Start here"}
            row = " &nbsp;&middot;&nbsp; ".join(f'<a href="{h}"><b>{short.get(x, x.replace("Open The Live", "Open the live").replace(" Tracker", " tracker"))} &rarr;</b></a>' for h, x in links)
            return pair("hero") + f'<p>{row}</p>' + (m.group(2) or "" if has_row else "")
        t = sub(r'<div class="actions">((?:<a class="btn[^>]*>[^<]*</a>)+)</div>(<p><a href="#buyer-list">.*?</p>)?', hero, t, 1) if 'data-pair="hero"' not in t else t
        t = t.replace('<a href="/start/"><b>Learn more &rarr;</b></a>', f'<a href="{BOOK}" data-book><b>Or schedule a 15-minute call with Chris &rarr;</b></a>')
    elif path.startswith(("/building-products/", "/specialty-distribution/")):
        if 'data-pair="hero"' not in t:
            t = sub(r'<div class="actions"><a class="btn" href="/business-valuation/">([^<]*)</a></div>', lambda m: pair("hero") + f'<p><a href="/business-valuation/"><b>{m.group(1)} &rarr;</b></a></p>', t, 1)
    elif path == "/business-valuation/":
        t = t.replace("Start My Free Valuation", "Get My Free Valuation")
        t = sub(r'(<a class="btn" href="#valuation-form">Get My Free Valuation</a>)<a class="btn btn-ghost" href="/start/">Learn More</a>', lambda m: m.group(1) + ask(ghost=True), t, 1)
        t = t.replace('<div class="actions"><a class="btn" href="#valuation-form">Get My Free Valuation</a><a class="btn btn-ghost" href="/start/#ask"', '<div class="actions" data-pair="hero"><a class="btn" href="#valuation-form">Get My Free Valuation</a><a class="btn btn-ghost" href="/start/#ask"')
    elif path in ("/thanks/", "/contact/"):
        t = sub(START_BTN, book(ghost=False), t)

    # the question form: hidden until someone asks for it; ask.js puts it beside the button that was used
    form = ask_form(path)
    if "<!--ask-->" in t:
        t = sub(r"<!--ask-->.*?<!--/ask-->", form, t, 1)
    else:
        t = sub(r"(\s*)(<footer class=\"site-footer)", lambda m: "\n" + form + "\n" + m.group(2), t, 1)
    if "/assets/js/ask.js" not in t:
        tag = '<script src="/assets/js/ask.js" defer></script>\n'
        at = t.find('<script src="/assets/js/utm.js"')  # before utm.js, so ad tags reach the bar's booking link too
        at = at if at > 0 else t.rfind("</body>")
        t = t[:at] + tag + t[at:]
    return t


def page_path(f):
    rel = f.parent.relative_to(HERE).as_posix()
    return "/404" if f.name == "404.html" else "/" if rel == "." else f"/{rel}/"


def run():
    n = 0
    for f in sorted(HERE.rglob("*.html")):
        if ".git" in f.parts or "content" in f.relative_to(HERE).parts: continue
        t = f.read_text(); t2 = apply(t, page_path(f))
        if t2 != t: f.write_text(t2); n += 1
    return n


if __name__ == "__main__":
    print("pages updated", run())
