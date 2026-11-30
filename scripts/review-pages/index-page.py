#!/usr/bin/env python3
# Created by Claude Code (guided by Peter van den Hamer) on 27/10/2026.

"""Build the index page of fcdegender.nl/hub/review/: a table with one row per country, with its club count and a link
to its page. The regions of a country, such as the afdelingen, are on the country's page. There is also a link to the
all-clubs page.
Readers save this one link instead of each page, so it should be regenerated whenever a page is added or updated.

Usage: python3 index-page.py

Reads the Level 1 files of every country in countries.py from the iOS repo's working tree, which should match what is
live on GitHub main. Names, regions and page paths come from countries.py too.
Writes one self-contained HTML file into ~/Desktop/review, which mirrors fcdegender.nl/hub/review, as index.html.
The texts on the page are Dutch, because the readers are Dutch.
"""

import datetime
import html
import sys

from banner import BANNER_CSS, BANNER_HTML
from footer import FOOTER_CSS, footer_html
from countries import COUNTRIES, PAGES, SITE, counts, join, warn_about_missing_clubs

if len(sys.argv) != 1:
    sys.exit("Usage: python3 index-page.py (no arguments)")

warn_about_missing_clubs()
OUTPUT = SITE / "index.html"


e = html.escape


def updated(path):
    page = SITE / path
    return datetime.date.fromtimestamp(page.stat().st_mtime).strftime("%d-%m-%Y") if page.exists() else ""


country_rows, total_fb, total = [], 0, 0
for country in COUNTRIES:
    fb, n = counts(c for _, c in country.clubs())
    total_fb, total = total_fb + fb, total + n
    regions = (f' <span class="muted">({len(country.regions)} {country.region_words[len(country.regions) > 1]})</span>' if country.regions
               else "")
    country_rows.append(f'<tr><td>{country.code}</td><td><a href="{country.page}">{e(country.name)}</a>{regions}</td>'
                        f'<td class="num"><a href="{country.page}">{n}</a></td>'
                        f'<td class="num">{updated(country.page)}</td></tr>')

clubs_updated = updated("clubs.html")

page = f"""<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fotoclubs per land</title>
<style>
  :root {{ --text: #222; --muted: #555; --line: #ccc; --bg: #fff; }}
  body {{ margin: 0 auto; max-width: 900px; padding: 16px; background: var(--bg); color: var(--text);
         font: 17px/1.45 -apple-system, "Helvetica Neue", Arial, sans-serif; }}
  h1 {{ font-size: 26px; margin: 8px 0; }}
  h2 {{ font-size: 21px; margin: 28px 0 8px; }}
  p {{ max-width: 46em; }}
  .scroll {{ overflow-x: auto; }}
  table {{ border-collapse: collapse; width: 100%; }}
  th, td {{ text-align: left; vertical-align: top; padding: 7px 8px; border-bottom: 1px solid var(--line); }}
  th {{ font-weight: 600; }}
  td.num, th.num {{ font-variant-numeric: tabular-nums; }}
  tr.total td {{ font-weight: 600; border-bottom: none; }}
  .muted, .help {{ color: var(--muted); }}
  .help {{ font-size: 15px; }}
  a {{ color: #0057A0; }}
{FOOTER_CSS}{BANNER_CSS}</style>
</head>
<body>
<h1>Fotoclubs in Photo Club Hub</h1>
<p>Overzicht van de fotoclubs die in de apps van Photo Club Hub staan. Voor elk land is er een kaart met de clubs, een
tabel per afdeling of regio, en een lijst van alle clubs. Bewaar deze pagina: de kaarten worden af en toe bijgewerkt.</p>
<p><a href="clubs.html">Alle {total} clubs in één lijst, met wat elke club bijzonder maakt</a>
<span class="muted">(bijgewerkt {clubs_updated})</span>. Handig voor een clubbestuur dat ideeën zoekt.</p>

<h2>Per land</h2>
<div class="scroll"><table>
<thead><tr><th>Land</th><th>Naam</th><th class="num">Clubs totaal</th><th>Kaart bijgewerkt</th></tr></thead>
<tbody>
{''.join(country_rows)}
<tr class="total"><td></td><td>Totaal</td><td class="num">{total}</td><td></td></tr>
</tbody>
</table></div>
{footer_html()}{BANNER_HTML}</body>
</html>
"""

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(page, encoding="utf-8")
print(f"{total} clubs ({total_fb} Fotobond), pages for {join(PAGES, 'and')}, written to {OUTPUT}")
