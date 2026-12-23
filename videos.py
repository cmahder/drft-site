"""YouTube videos placed on site pages.

Each player shows the video's thumbnail and loads YouTube only when clicked (assets/js/video.js),
so pages stay fast. place() inserts a block before or after the page section whose <h2> holds the
given heading text.
"""
from html import escape as e

BOOK = "https://calendly.com/chris-drftadvisory/drft-intro"


def player(vid, title, short=False, length=""):
    thumb = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
    return (f'<button type="button" class="yt{" yt-short" if short else ""}" data-yt="{vid}" data-title="{e(title)}" aria-label="Play video: {e(title)}">'
            f'<img src="{thumb}" alt="" loading="lazy"><span class="yt-play" aria-hidden="true"></span>'
            f'{f"<span class=yt-len>{e(length)}</span>" if length else ""}</button>')


def feature(vid, title, eyebrow, heading, copy, cta=None, short=False, length=""):
    """Video beside a heading, short copy and an optional button."""
    btn = f'<div class="actions"><a class="btn" href="{cta[1]}">{e(cta[0])}</a></div>' if cta else ""
    return (f'<section class="section tight vfeature{" vf-short" if short else ""}"><div class="wrap">'
            f'<div class="vf-media">{player(vid, title, short, length)}</div>'
            f'<div class="vf-copy"><div class="eyebrow">{e(eyebrow)}</div><h2 class="h3">{e(heading)}</h2><p>{e(copy)}</p>'
            f'<p class="vf-title">&#9654; {e(title)}{f" &middot; {e(length)}" if length else ""}</p>{btn}</div></div></section>')


def series(heading, copy, episodes, cta):
    """One player with selectable episodes underneath. episodes: [(vid, title, length)]."""
    first = episodes[0]
    eps = "".join(f'<li><button type="button" class="ep{" on" if k == 0 else ""}" data-yt="{v}" data-title="{e(t)}">'
                  f'<span class="ep-n">{k + 1:02d}</span><span class="ep-t">{e(t)}</span><span class="ep-l">{e(l)}</span></button></li>'
                  for k, (v, t, l) in enumerate(episodes))
    return (f'<section class="section tight vseries" id="financials-series"><div class="wrap">'
            f'<div class="eyebrow">Free Video Series</div><h2 class="h3">{e(heading)}</h2><p class="lead" style="font-size:17px;max-width:760px">{e(copy)}</p>'
            f'<div class="vs-grid"><div class="vs-player">{player(first[0], first[1], length=first[2])}</div>'
            f'<div class="vs-list"><ol>{eps}</ol><a class="btn" href="{cta[1]}">{e(cta[0])}</a></div></div></div></section>')


def more(heading, items):
    """Expandable rows, one video each. items: [(label, vid, title)]."""
    rows = "".join(f'<details class="vmore"><summary>{e(label)}<span>{e(title)}</span></summary><div class="vmore-body">{player(vid, title)}</div></details>'
                   for label, vid, title in items)
    return f'<section class="section tight"><div class="wrap narrow"><h2 class="h3">{e(heading)}</h2><div class="faq">{rows}</div></div></section>'


def side(html, heading, vid, title, short=False, caption="", through=None):
    """Put a player to the right of the section whose h2 contains heading.
    With through, the following sections up to the one holding that heading join the same block, so the video sits beside all of them."""
    i = html.find(heading)
    if i < 0: return html, False
    s = html.rfind("<section", 0, i); t = html.find("</section>", i)
    if through:
        j = html.find(through, t)
        if j < 0: return html, False
        end = html.find("</section>", j)
        # drop the tags that close one section's wrap and open the next, so the sections share one wrap
        joined = html[s:end].replace('</div></section><section class="section tight"><div class="wrap">', '')
        html = html[:s] + joined + html[end:]
        t = html.find("</section>", s)
    w = html.find('<div class="wrap">', s)
    inner_start = w + len('<div class="wrap">'); inner_end = html.rfind("</div>", s, t)
    media = f'<div class="vside-media{" short" if short else ""}">{player(vid, title, short)}{f"<p class=vside-cap>&#9654; {e(caption)}</p>" if caption else ""}</div>'
    new = html[:w] + '<div class="wrap vside"><div class="vside-text">' + html[inner_start:inner_end] + '</div>' + media + html[inner_end:]
    return new, True


SIDE = {
    "business-valuation/index.html": [
        ("What Moves Your Value Up or Down", "LhBCRwm_x7w", "Your Biggest Customer Built Your Business. Now It Could Cost You.", True,
         "Is one customer too big a share of your sales?", None),
    ],
    "sell-side-advisory/index.html": [
        ("Why Sell-Side Advisory Matters", "e7ZwumACI5w", "An LOI After One Phone Call? You Don't Have to Sign It", True,
         "Got an unsolicited offer? You don't have to sign it.", "Who This is For"),
    ],
}


def place(html, heading, block, where):
    """Put block before or after the <section> whose h2 contains heading. Returns (html, found)."""
    i = html.find(heading)
    if i < 0: return html, False
    s = html.rfind("<section", 0, i)
    t = html.find("</section>", i) + len("</section>")
    return (html[:s] + block + html[s:] if where == "before" else html[:t] + block + html[t:]), True


INTRO = ("nxAN681X_o8", "Meet Chris Mahder")

PLACEMENTS = {
    "business-valuation/index.html": [
        ("What Moves Your Value Up or Down", "before", feature(
            "NtPg2u1TkC4", "Factors That Boost Your Valuation", "Watch", "What Makes One Business Worth More Than Another?",
            "Two businesses can generate the same amount of profit and receive very different offers. Chris explains what buyers look for and what business owners can do to improve their valuation before going to market.",
            ("Get My Free Valuation", "#valuation-form"), length="6:37")),
        ("Frequently Asked Questions", "before", more("Go Deeper On Your Numbers", [
            ("Understanding Adj. EBITDA", "4rjru8O52b0", "From Net Income to Adj. EBITDA"),
            ("Personal expenses and adjustments", "BfeE0dDJtAE", "Personal Add-Backs"),
            ("Normalizing owner compensation", "M9po7lE0m04", "Owner Comp and Rent"),
            ("Expenses that won't happen again", "8cSpoNsjnpw", "One-Time Items")])),
        ("Frequently Asked Questions", "before", feature(
            "e7ZwumACI5w", "An LOI After One Phone Call? You Don't Have to Sign It", "Unsolicited Offers", "Got An Offer You Didn't Ask For?",
            "A buyer who sends a letter of intent after one phone call is pricing your business before they really know it. Know what your business is worth before you respond, and don't sign anything on the first call.",
            ("Get My Free Valuation", "#valuation-form"), short=True)),
    ],
    "exit-readiness/index.html": [
        ("The seven areas buyers look at", "after", series(
            "Getting Your Financials Ready For A Sale",
            "Learn how a prospective buyer will evaluate your financial statements before you enter the market.",
            [("J5BtTLE_W2E", "Presentation Matters", "3:07"), ("PDeTEc0o1l8", "How a Buyer Reads Your P&L", "3:12"),
             ("4rjru8O52b0", "From Net Income to Adj. EBITDA", "14:25"), ("BfeE0dDJtAE", "Personal Add-Backs", "5:47"),
             ("M9po7lE0m04", "Owner Compensation and Rent", "6:54"),
             ("8cSpoNsjnpw", "One-Time Items", "3:38")],
            ("Take The Free Exit Readiness Assessment", "/exit-readiness/#program"))),
        ("The seven areas buyers look at", "after", feature(
            "LhBCRwm_x7w", "Your Biggest Customer Built Your Business. Now It Could Cost You.", "Customer Concentration", "Is One Customer Too Big A Share Of Your Sales?",
            "The customer that helped you grow can become the first thing a buyer worries about. If one account is a large share of revenue, buyers will price in that risk, so it is worth addressing before you go to market.",
            ("Book A Call", BOOK), short=True).replace('class="section tight vfeature', 'id="concentration" class="section tight vfeature', 1)),
    ],
    "sell-side-advisory/index.html": [
        ("The Process, With Timelines and Deliverables", "after", feature(
            "fApFim205rw", "Cash Is King: Ranking Every Piece of a Purchase Price", "Comparing Offers", "A $10 Million Offer Isn't Always Worth $10 Million.",
            "Cash at close, seller notes, earnouts and rollover equity are not worth the same. Chris ranks every piece of a purchase price, so you can compare letters of intent on what you will actually receive.",
            ("Book A Call", BOOK))),
    ],
    "fire-life-safety/index.html": [
        ("Most Active Buyers", "before", feature(
            "LCjAVI-fZKE", "Ranking 10 Fire Safety Companies", "Watch", "Ranking 10 Fire Safety Companies",
            "Which fire safety businesses draw the most buyer interest? Chris ranks ten and explains what buyers want.")),
    ],
}
