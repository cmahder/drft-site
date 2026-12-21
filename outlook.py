"""Industry Outlook section for each industry page: a third-party outlook for the next year or two,
then the tailwinds and headwinds DRFT is watching. Update when the sources publish new forecasts."""
import html

JCHS = ("Harvard Joint Center for Housing Studies, LIRA, July 2026", "https://www.jchs.harvard.edu/press-releases/remodeling-spending-poised-further-slowdown")
AIA = ("AIA Consensus Construction Forecast, July 2026", "https://www.aia.org/resource-center/july-2026-consensus-construction-forecast")
NAHB = ("NAHB, December 2026", "https://eyeonhousing.org/2026/12/housing-market-in-deep-freeze-as-2027-approaches/")
FMI = ("FMI 2026 Building Products Market Overview, via DRFT", "https://deals.drftadvisory.com/market-outlook/building-products-growth-outlook-2030/")
RESI = ("DRFT Residential Construction Outlook, Fall 2026", "https://drftadvisory.com/blog/residential-construction-outlook-fall-2026/")
FERG = ("Ferguson 2Q 2026 results, Modern Distribution Management", "https://www.mdm.com/news/operations/earnings/ferguson-posts-healthy-2q-sales-growth-on-nonres-strength/")

LIRA_LINE = ("Harvard's Joint Center for Housing Studies projects growth in home improvement and repair spending slowing to 0.5% by the second quarter of 2027, "
             "with annual spending of about $519Bn. NAHB expects single-family construction to decline further in 2027, with builder sentiment tied for its lowest reading since 2011.")

OUTLOOK = {
 "fls": ("APi Group, the largest US fire and life safety services company, said in December 2026 it is on track to reach $10Bn of revenue in 2027, a year ahead of plan, while leading with inspection and service work. "
         "The AIA's July 2026 forecast projects institutional building spending up 2.7% in 2027, healthcare up 4.4% and data centers up 25%.",
         ["Code-required inspection, testing and maintenance that repeats every year", "Data center and healthcare construction adding new systems to inspect", "Large platforms still buying to add inspection and service capacity"],
         ["Hiring and keeping licensed and NICET-certified technicians", "Manufacturing construction projected to fall 11.6% in 2026 and 0.6% in 2027", "Slower new construction outside data centers, which feeds future inspection work"],
         [("APi Group, December 2026", "https://finviz.com/news/434109/api-group-provides-update-on-2026-outlook-and-positioning-to-reach-10-billion-revenue-target-in-2027"), AIA]),
 "hvac": ("FMI's December 2026 building products overview sizes US HVAC demand at $187.0Bn in 2026, growing about 3.8% a year to 2030, the largest share of building products growth. Lennox said in October 2026 that residential end markets began stabilizing after a weak year, while its commercial business is expected to grow about 23% in 2026. "
          "Bosch said in February 2026 it expects the residential replacement cycle to return in 2027, with strong single-digit growth.",
          ["An aging installed base of residential equipment coming due for replacement", "Commercial and data center cooling demand", "Maintenance agreements that hold up when replacement demand is soft"],
          ["Homeowner affordability and elevated mortgage rates", "Equipment cost inflation, including tariffs, which Lennox expects to continue into 2027", "Single-family starts at a six-year low, weighing on new construction work"],
          [FMI, ("Lennox Q3 2026, ACHR News", "https://www.achrnews.com/articles/166928-lennox-residential-hvac-revenue-improves-in-q3"), ("Bosch, ACHR News, February 2026", "https://www.achrnews.com/articles/165768-bosch-hvac-replacements-to-ramp-up-again-in-2027-later-2026"), NAHB]),
 "plumbing": ("FMI expects US plumbing product demand to dip 1.8% in 2026, then grow about 2.7% a year to 2030, with nonresidential about two-thirds of demand. "
              "Ferguson, the largest US plumbing distributor, raised its 2026 outlook to mid-single-digit sales growth, with nonresidential sales up 8% and residential up 2% in its June 2026 quarter. "
              "Harvard's Joint Center for Housing Studies projects home improvement and repair spending growth slowing to 0.5% by mid-2027.",
              ["Repair and replacement needs of an aging housing stock", "Nonresidential and industrial demand, including data centers", "Water heater, drain and repipe work that homeowners cannot put off"],
              ["Remodeling spending growth slowing into 2027", "Low home sales and single-family starts", "Hiring and keeping licensed plumbers"],
              [FMI, FERG, JCHS]),
 "electrical": ("The AIA's July 2026 forecast projects nonresidential building spending up 3.0% in 2027, driven largely by data centers, which are projected to grow 25% and reach roughly 8% of nonresidential building spending. "
                "Excluding data centers, commercial spending is projected up about 1%. Per ABC data cited by EC&M in December 2026, contractors with data center work saw backlog rise to 11.5 months, while others fell to 7.6 months.",
                ["Data center buildouts, where electrical can be 20% to 30% of construction cost", "Healthcare construction projected up 4.4% in 2027", "Grid, utility and power upgrades"],
                ["Weaker backlog for contractors without data center work", "Manufacturing construction projected to fall in 2026 and 2027", "Residential new construction at multi-year lows"],
                [AIA, ("EC&M, December 2026", "https://www.ecmweb.com/industry-viewpoint/blog/55425356/sizing-up-the-2027-electrical-construction-market")]),
 "pest": ("Rollins, the largest US pest control company, targets 7% to 8% organic growth over the medium term plus 2% to 3% from acquisitions, and describes the US market as over $20Bn with secular tailwinds and room for further adoption.",
          ["Recurring service that customers keep in most economies", "Growth in commercial accounts and ancillary services", "A fragmented market with active acquirers"],
          ["Hiring and keeping technicians", "Vehicle, fuel and insurance costs", "Price sensitivity among residential customers"],
          [("Rollins, May 2026", "https://www.nasdaq.com/press-release/rollins-reinforces-long-term-value-creation-strategy-and-medium-term-growth-algorithm")]),
 "garage": ("Single-family starts are forecast at about 900,000 a year through 2028, and repair and remodel spending is expected to stay near $520Bn, as homeowners with low mortgage rates stay put longer. " + LIRA_LINE,
            ["Aging doors and openers coming due for replacement", "Smart opener and upgrade work", "Commercial door and dock service tied to warehouses and distribution"],
            ["Remodeling spending growth slowing into 2027", "Low home sales, which slow move-in upgrades", "Single-family starts at a six-year low, weighing on builder installs"],
            [RESI, JCHS, NAHB]),
 "food": ("The National Restaurant Association projects 2026 restaurant and foodservice sales of $1.55T, with real growth of 1.3%. More than nine in ten operators cite food, labor, insurance, energy and card fees as significant challenges, and 42% reported their restaurant was not profitable last year.",
          ["Steady consumer demand for eating out", "Operator investment in automation and new technology", "Institutional customers such as schools and healthcare"],
          ["Operator margin pressure, which can delay equipment purchases and remodels", "Food, labor and energy cost inflation", "Independent restaurant closures"],
          [("National Restaurant Association, February 2026", "https://www.restaurant.org/research-and-media/media/press-releases/persistent-cost-increases-and-enduring-demand-will-shape-the-restaurant-industry-in-2026")]),
 "spec-dist": ("Ferguson raised its 2026 outlook to mid-single-digit sales growth, with industrial customers up 18% and nonresidential up 8% in its June 2026 quarter, while residential grew 2%. "
               "The AIA projects nonresidential building spending up 3.0% in 2027, led by data centers.",
               ["Industrial and data center demand", "Repeat maintenance, repair and replacement orders", "Distributors adding value-added services and buying smaller competitors"],
               ["Residential softness into 2027", "Manufacturing construction projected to fall in 2026 and 2027", "Price and tariff swings that make margins harder to read"],
               [FERG, AIA]),
 "landscape": ("BrightView, the largest US commercial landscaper, guided fiscal 2027 maintenance revenue growth of 3% to 4%, its third straight quarter of maintenance growth, while development revenue is expected to fall about 10% at the midpoint and snow revenue to come in lower. Customer retention reached about 84.5%.",
               ["Commercial maintenance demand returning to growth", "Steady contract renewals", "A fragmented market with active acquirers"],
               ["Development and install work tied to slow residential construction", "Fuel costs", "Labor availability and turnover"],
               [("BrightView Q4 fiscal 2026 call, November 2026", "https://www.marketbeat.com/instant-alerts/transcript-brightview-q4-earnings-call-highlights-2026-11-11/")]),
 "waste": ("Republic Services expects consistent mid-single-digit revenue growth over the long term. In its September 2026 quarter, small and large container volumes both grew for the first time in more than three years, and customer retention is above 94%.",
           ["An essential service with steady pricing", "Commercial container volumes growing again", "Environmental services and special waste growth"],
           ["Slower construction activity, which affects roll-off volumes", "Fuel, labor and truck costs", "Recycled commodity price swings"],
           [("Republic Services Q3 2026", "https://www.webull.com/news/15857652947196928"), AIA]),
 "cleaning": ("ABM, the largest US facility services company, guided fiscal 2027 organic revenue growth of 3.5% to 4.5%. Its manufacturing and distribution segment, led by technology customers, grew 24% in its most recent quarter, while its business and industry segment was roughly flat.",
              ["Technology, manufacturing and distribution facilities", "Education and aviation contracts", "Owners outsourcing facility services"],
              ["Elevated office vacancy", "Wage pressure and turnover", "Accounts lost on rebid"],
              [("ABM, December 2026", "https://finviz.com/news/434055/abm-reports-fourth-quarter-and-full-fiscal-2026-results-and-provides-fiscal-2027-outlook")]),
 "pool": ("Pool Corp, the largest pool supply distributor, grew sales 4% in its September 2026 quarter, about 3 points of it from price. Maintenance and repair of existing pools held up, while new pool construction remains slow with higher interest rates and a soft housing market. Single-family starts are forecast at about 900,000 a year through 2028.",
          ["A large installed base of pools that need chemicals, parts and repairs every year", "Price increases on chemicals and equipment", "Equipment upgrades such as variable-speed pumps and automation"],
          ["Slow new pool construction", "Consumer caution on discretionary projects", "Freight and operating costs"],
          [("Pool Corp Q3 2026, IBTimes", "https://www.ibtimes.com.au/pool-corp-shares-surge-earnings-beat-guidance-1877211"), RESI]),
 "rental": ("The American Rental Association's August 2026 forecast projects US equipment rental revenue growth of 3.4% in 2026, 4.4% in 2027 and 5.1% in 2028.",
            ["Contractors continuing to rent rather than own", "Infrastructure and data center projects", "Specialty rental categories"],
            ["Flat housing starts and lower home improvement spending", "Energy costs and inflation, which limit rate cuts", "Fleet costs and financing rates"],
            [("American Rental Association, August 2026", "https://www.forconstructionpros.com/rental/rental-business/press-release/22972607/american-rental-association-ara-rental-market-forecast-34-annual-growth")]),
 "diesel": ("ACT Research expects truckload freight rates to rise about 14% in 2027 as capacity tightens, with heavy truck production returning toward peak levels in 2028. The EPA's 2027 truck emissions rules were still not final as of December 2026.",
            ["Fleets keeping older trucks longer while emissions rules are uncertain", "Higher freight rates improving fleet cash flow", "Vocational fleets in waste, utilities and government"],
            ["Carrier profits squeezed by driver wages, fuel and operating costs", "Shrinking driver supply", "Hiring and keeping diesel technicians"],
            [("ACT Research via The Trucker, December 2026", "https://www.thetrucker.com/trucking-news/business/freight-rates-expected-to-climb-in-2027-but-higher-profits-arent-guaranteed")]),
 "bp-dist": ("FMI's December 2026 overview expects seven major building products categories to add about $90.2Bn of material value from 2025 to 2030, about 3.7% a year, with nonresidential gaining share. Ferguson grew residential sales 2% and nonresidential 8% in its June 2026 quarter. " + LIRA_LINE,
             ["Repair and replacement demand from an aging housing stock", "Nonresidential and data center construction", "Distributors buying smaller competitors"],
             ["Remodeling spending growth slowing into 2027", "Single-family starts at a six-year low", "Price and tariff swings"],
             [FMI, FERG, JCHS, NAHB]),
 "bp-mfg": ("FMI's December 2026 overview expects seven major building products categories to add about $90.2Bn of material value from 2025 to 2030, about 3.7% a year, with HVAC and windows and doors making up 71% of the growth. The AIA projects nonresidential building spending up 3.0% in 2027, with data centers up 25% and manufacturing construction down 0.6%. " + LIRA_LINE,
            ["Data center, healthcare and institutional construction", "Repair and replacement demand from an aging housing stock", "Strategic and PE buyers looking for niche products"],
            ["Single-family starts at a six-year low", "Remodeling spending growth slowing into 2027", "Raw material, energy and tariff costs"],
            [FMI, AIA, JCHS, NAHB]),
}

def section(key, name):
    if key not in OUTLOOK: return ""
    e = lambda s: html.escape(s, quote=True)
    text, tail, head, srcs = OUTLOOK[key]
    li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
    src = " &middot; ".join(f'<a href="{e(u)}" rel="nofollow noopener" target="_blank">{e(n)}</a>' for n, u in srcs)
    return f"""<section class="section" id="outlook"><div class="wrap"><h2 class="h3">{e(name)} Industry Outlook</h2>
  <p class="lead" style="font-size:16px;max-width:820px">{e(text)}</p>
  <div class="cardgrid"><div class="card"><h3>Tailwinds We Are Watching</h3><ul class="olist">{li(tail)}</ul></div><div class="card"><h3>Headwinds We Are Watching</h3><ul class="olist">{li(head)}</ul></div></div>
  <p style="font-size:14px;color:var(--soft);margin-top:12px">Sources: {src}</p>
</div></section>"""
