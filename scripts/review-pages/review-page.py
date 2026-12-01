#!/usr/bin/env python3
# Created by Claude Code (guided by Peter van den Hamer) on 19/10/2026.

"""Build a review page (map + table) of the clubs of one region, such as a Fotobond afdeling, for the region's contact
(Data#68), or of a whole country.

Usage: python3 review-page.py <key>      a region, e.g. 06 or BE-Antwerpen, or a country code, e.g. NL or BE
The keys, and everything else that differs per country, come from countries.py.
Reads the Level 1 files of that region or country from the iOS repo's working tree, which should match what is live on
GitHub main, so the page shows what the reader sees in the apps.
Writes one self-contained HTML file into ~/Desktop/review, which mirrors fcdegender.nl/hub/review, at the same path
as online, e.g. nederland/afd06/index.html or belgie/index.html.
The texts on the page are Dutch, because the reader is Dutch.

Generalized from review-page-03.py, which also compared a search draft against the file. Here the review comes
after the data went live, so the page shows only the file.
"""

import datetime
import html
import json
import math
import sys

from banner import BANNER_CSS, BANNER_HTML
from footer import FOOTER_CSS, footer_html
from status import status, status_entry
from countries import COUNTRIES, PAGES, SITE, link, warn_about_missing_clubs
from region_table import REGION_TABLE_CSS, region_section

if len(sys.argv) != 2 or sys.argv[1] not in PAGES:
    sys.exit(f"Usage: python3 review-page.py <key>, one of {', '.join(PAGES)}")
warn_about_missing_clubs()

KEY = sys.argv[1]
COUNTRY, REGION = PAGES[KEY]  # REGION is None on a country's page
COUNTRY_PAGE = REGION is None
PAGE = COUNTRY.page if COUNTRY_PAGE else COUNTRY.page_of(REGION)
OUTPUT = SITE / PAGE
HEADING = ("Fotoclubs in " + (COUNTRY.name if COUNTRY_PAGE
                              else f"{COUNTRY.region_word} {REGION.number}, {REGION.name}" if REGION.number
                              else REGION.name))
# What a page of this kind has, so the code below never asks which country it is:
SHOWS_REGIONS = COUNTRY_PAGE and bool(COUNTRY.regions)  # a color per region and a column with its name
NUMBERED_PINS = COUNTRY_PAGE and bool(COUNTRY.numbered_regions)  # the region's number in pins and legend
COLORED_BY_FOTOBOND = not COUNTRY_PAGE and COUNTRY.has_fotobond
# The region's page has the color that its pins have on the country's page, unless its colors mean Fotobond or not.
COLORED_AS_REGION = not COUNTRY_PAGE and not COUNTRY.has_fotobond
# On a Fotobond country's page the colors are the regions', so the pop-ups say who is a member.
MEMBERSHIP_IN_POPUPS = COUNTRY_PAGE and COUNTRY.has_fotobond


def text_color(background):
    """Black or white, whichever reads better on the background color."""
    r, g, b = (int(background[i:i + 2], 16) for i in (1, 3, 5))
    return "#000" if 0.299 * r + 0.587 * g + 0.114 * b > 140 else "#fff"


# Short notes per club, keyed by afdeling number, or by country code for a club without one, and then by nickName
# (unique across all files): mostly how its name or town was chosen, because fullName and town identify a club and are
# costly to change later.
NOTES = {
    "03": {
        "fcAfovera": "De website noemt nog bijeenkomsten bij leden thuis; de markering blijft op de Maasstraat.",
        "fcBorgerOdoorn": "De website noemt nog het lidmaatschap van de Fotobond.",
        "afvGoedLicht": "Vaak afgekort tot AFV Goed Licht.",
        "fgMeppel": "Bij de KvK heet de club Fotogroep Meppel.",
        "fcDWolden": "Schrijfwijze \"FotoClub\", zoals de club zelf.",
        "fcSpijkerboor": "Dicht bij de grens met Groningen.",
    },
    "06": {
        "fcCreashot": "Naam zoals in de kop van de website van de club.",
        "fkDuiven": "Fotoklub met een k, zoals de club het zelf schrijft.",
        "fcLingewaard": "Plaats Angeren: daar komt de club bijeen.",
        "nfRivierenland": "Plaats Zetten: daar komt de club bijeen.",
        "fcZelfontspanners": "Plaats Nijmegen, zoals op de website van de club.",
        "fcPositieven": "Een andere club dan De Positieven in Beuningen.",
        "fcPositievenBeuningen": "Een andere club dan De Positieven in Tiel.",
    },
    "15": {
        "afvPrinsenbeek": "AFV voluit geschreven, zoals bij elke club. De website noemt de club Fotoclub AFVP Etten-Leur.",
        "afvOntspanner": "AFV voluit geschreven, zoals bij elke club.",
        "afvKontrast": "AFV voluit geschreven, zoals bij elke club.",
        "TAFV": "Naam voluit, zoals op de website van de club.",
        "faRijen": "Naam zoals op de website van de club; de Fotobond schrijft FA-Rijen.",
        "fgPerspectiefW": "Fotogroep, zoals op de website van de club; de Fotobond schrijft Fotoclub.",
        "fgBelcrum": "Plaats Breda, wijk Belcrum; de Fotobond noemt 's-Hertogenbosch.",
        "fcMoerdijk": "Markering bij de expositieplek in Zevenbergen.",
        "fgTEMA": "Plaats Tilburg, zoals bij de Fotobond; markering bij de expositieplek in Moergestel.",
        "fgHuiskamer": "De website fgdehuiskamer.nl bestaat niet meer.",
        "fcSilhouetGilze": "De website fc-silhouet.nl bestaat niet meer.",
        "fgWestBrabant": "De website fgwestbrabant.nl toont alleen een lege pagina.",
        "fc4Zoom": "Geen eigen website gevonden; gegevens uit een aankondiging van Galerie Arsis (2025). Markering bij die expositieplek.",
        "fcGBBreda": "Naam zoals op de pagina van Groei & Bloei Breda.",
        "fcFocusUdenhout": "Komt bij een lid thuis bijeen in Biezenmortel; markering in het midden van Biezenmortel, niet bij het huis.",
    },
    "16": {
        "fgRiethoven": "Fotokring, zoals de club zelf; de Fotobond schrijft Fotogroep.",
        "fgDeGender": "Fotogroep, zoals de club zelf; de Fotobond schrijft Fotoclub.",
        "fgFocus": "Naam zoals de club zelf; de Fotobond schrijft FG Focus.",
        "fcAFC68": "Naam voluit; de Fotobond schrijft AFC68.",
        "fcKiekus": "Plaats Wanroij, de officiële spelling; de Fotobond schrijft Wanroy.",
        "fcBGC": "Plaats Sint Agatha; de Fotobond noemt Oeffelt.",
        "fcRapenland": "Volgens de Fotobond club 1626; dat nummer staat nog niet in de apps.",
        "fegGemert": "Heeft Fotobond-nummer 1632 in de apps, maar staat niet op de ledenlijst van de Fotobond.",
    },
    "BE": {
        "KFSA": "Plaats Lille: daar vergadert de club sinds 2024. Fotogroep Antwerpen noemt Antwerpen.",
        "fcNenufar": "Plaats Sint-Antonius, zoals de club het zelf schrijft. Fotogroep Antwerpen noemt Zoersel.",
        "fcIrisBegijnendijk": "Plaats Begijnendijk, waar de club vergadert. Fotogroep Antwerpen noemt Begijnendijk-Betekom.",
        "Lenske": "Plaats Boortmeerbeek, zoals de club zich noemt; het clublokaal ligt in Hever.",
        "fcKeerpunt65": "Vroeger Foto-Diaclub Keerpunt '65.",
        "Kollectiv9": "Markering op de plaats van de tentoonstelling in 2025; waar het collectief samenkomt, weten we niet.",
        "viZie": "Markering op de plaats van de tentoonstelling in 2026; waar het collectief samenkomt, weten we niet.",
        "fgSpectrumBerchem": "Naam zoals op de website van de club; Fotogroep Antwerpen noemt Koninklijke Fotokring Spectrum.",
        "fotokunstDuffel": "Twijfel: de website is sinds 2019 niet veranderd.",
        "kritika": "Twijfel: het nieuwste bericht op de website is van oktober 2024.",
    },
}

# Clubs whose afdeling is in doubt, keyed by nickName, with the question. They are in the apps either way: the
# afdeling only decides which file holds them.
DOUBTS = {}

# The line height centers the number in the 18 px map pin: its 3 px border leaves 12 px, where .pin's own line height
# of 16 px fits the 1 px border of the other pins.
GHOST_CSS = "background: rgba(255, 255, 255, 0.75); border: 3px dotted #000; line-height: 12px;"

# key: (label, CSS for the map pin and the legend dot); colors from the Okabe-Ito palette, safe for color blindness,
# except where a country's regions need more colors than it has (see countries.py).
# This is also the legend's order, most important first. Which status a club gets is decided in row().
# Only the kinds that this page can have. A region's key is its file name, which no other region has.
STATUS = {}
if COLORED_BY_FOTOBOND:
    STATUS["fotobond"] = ("Lid van de Fotobond", "background: #009E73;")
    STATUS["other"] = ("Geen lid van de Fotobond", "background: #E69F00;")
if SHOWS_REGIONS:
    for r in COUNTRY.regions:
        STATUS[r.file] = (r.name, f"background: {r.color};" + (f" color: {text_color(r.color)};" if r.number else ""))
if COLORED_AS_REGION:
    STATUS[REGION.file] = (f"Club in {REGION.name}", f"background: {REGION.color};")
STATUS |= {
    "plain": (f"Club in {COUNTRY.name}", "background: #0072B2;"),  # blue, as the apps use for museums and unmarked pins
    "doubt": (f"Twijfel: welke {COUNTRY.region_word}?", "background: #999999;"),
    # A club that stopped, or may have, is a ghost: a dotted ring with a pale fill, less prominent than the active
    # clubs but clear against the map. The two keys are the `status` values of status.py, and the labels are the apps'
    # Dutch ones ("No longer active" and "May no longer be active" in the Data package's String Catalog), so a reader
    # sees the same words here as in the apps. Not "gestopt", which next to the Fotobond labels could read as having
    # left the Fotobond.
    "inactive": ("Niet meer actief", GHOST_CSS),
    "possiblyInactive": ("Mogelijk niet meer actief", GHOST_CSS),
}
GHOSTS = ("inactive", "possiblyInactive")
# The two ghosts look the same, as in the apps, so they share one legend entry.
GHOST_LEGEND = "(Mogelijk) niet meer actief"
MONTHS = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober",
          "november", "december"]


def remark_nl(club):
    for r in club.get("optional", {}).get("remark", []):
        if r["language"] == "NL":
            return r["value"]
    return ""


def ghost_note(club):
    """For a club that stopped or may have: its label, and when we noted it (the date of the deciding log entry).
    Empty for an active club. Never the log entry's text or author, which aren't for a public page (Data#91)."""
    entry = status_entry(club)
    if entry is None or entry["status"] not in GHOSTS:
        return ""
    label = STATUS[entry["status"]][0]
    try:
        day = datetime.date.fromisoformat(entry.get("date", ""))
        return f"{label}, genoteerd op {day.day} {MONTHS[day.month - 1]} {day.year}."
    except (TypeError, ValueError):  # a missing or malformed date doesn't make the club active again
        return f"{label}."


def row(region, club):
    """`region` is the region whose file the club is in, or None."""
    i, o = club["idPlus"], club.get("optional", {})
    number = o.get("nlSpecific", {}).get("fotobondNumber")
    ghost = ghost_note(club)
    notes_key = COUNTRY.key_of(region)
    doubt = DOUBTS.get(notes_key, {}).get(i["nickName"], "")
    note = " ".join(n for n in (ghost, NOTES.get(notes_key, {}).get(i["nickName"], ""), doubt) if n)
    shown = region if SHOWS_REGIONS else None
    return {
        "name": i["fullName"], "town": i["town"],
        "region": f"{shown.number} {shown.name}".strip() if shown else "",
        "regionPage": COUNTRY.page_of(shown),
        "pin": shown.number.lstrip("0") if shown else "",  # what is printed in the pin
        "lat": club["coordinates"]["latitude"], "lon": club["coordinates"]["longitude"],
        "site": o.get("website", ""), "number": number, "remark": remark_nl(club), "note": note, "ghost": ghost,
        # the first that applies wins: inactive or possiblyInactive, doubt, the region, fotobond or other, plain
        "status": (status(club) if ghost else "doubt" if doubt else shown.file if shown
                   else region.file if COLORED_AS_REGION
                   else ("fotobond" if number else "other") if COLORED_BY_FOTOBOND else "plain"),
    }


# The afdeling's personal members (nickName Persoonlijk<NN>) are listed as one pseudo-club, as in the apps.
# A rejected club (not in scope, such as an art circle) is left out, as the apps never show it. It is named on stderr,
# so it doesn't go missing without a word.
club_entries = [(region, club) for region, club in COUNTRY.clubs() if COUNTRY_PAGE or region == REGION]
for _, club in club_entries:
    if status(club) == "rejected":
        print(f"Note: {club['idPlus']['fullName']} is rejected, so it is not on the page", file=sys.stderr)
rows = sorted((row(region, c) for region, c in club_entries if status(c) != "rejected"),
              key=lambda r: (r["town"].casefold(), r["name"].casefold()))
# The counts in the intro are of the active clubs, as on the index page; clubs that stopped or may have get a sentence
# of their own.
ghosts = sum(1 for r in rows if r["ghost"])
active = len(rows) - ghosts
members = sum(1 for r in rows if r["number"] and not r["ghost"])

# A note or doubt whose club isn't in this file would silently go missing, for example after the club moved to another
# afdeling or got another nickName.
# The warning says where the club is now, so the entry can be moved at once. That needs a look at every file, which is
# only done when there is something to warn about.
def where_now(nick_name):
    """The NOTES key of the club that has this nickName, in any country, or None."""
    return next((country.key_of(region) for country in COUNTRIES for region, c in country.clubs()
                 if c["idPlus"]["nickName"] == nick_name), None)


# The keys that a club on this page can have. One that isn't in NOTES or DOUBTS has no entries to check.
# The clubs compared are all those of the country that share the key, not only this page's: regions without a number
# share their country's.
for notes_key in dict.fromkeys(COUNTRY.key_of(r) for r in ([*COUNTRY.regions, None] if COUNTRY_PAGE else [REGION])):
    nick_names = {c["idPlus"]["nickName"] for region, c in COUNTRY.clubs() if COUNTRY.key_of(region) == notes_key}
    for table_name, table in (("NOTES", NOTES), ("DOUBTS", DOUBTS)):
        for nick_name in sorted(table.get(notes_key, {}).keys() - nick_names):
            now = where_now(nick_name)
            advice = (f"the club is now in {now}: move the entry to {now} in {table_name}" if now
                      else "no club has that nickName any more: rename or remove the entry")
            print(f"Warning: {table_name} has an entry for {nick_name} under {notes_key}, but that club is not there; "
                  f"{advice}", file=sys.stderr)

# Clubs meeting at the same venue, or both pinned to their town centre, have pins a few meters apart, which look like
# one pin at any zoom. Such a group is drawn as a small ring of pins around its spot, a fixed number of screen pixels
# apart; each pin keeps its true coordinates, so the spread is only on this page, not in the data.
NEAR_M, SPREAD_PX = 50, 11


def meters(a, b):
    dy = (a["lat"] - b["lat"]) * 111_320
    dx = (a["lon"] - b["lon"]) * 111_320 * math.cos(math.radians(a["lat"]))
    return math.hypot(dx, dy)


groups = []
for r in rows:
    group = next((g for g in groups if any(meters(r, other) < NEAR_M for other in g)), None)
    if group is None:
        groups.append([r])
    else:
        group.append(r)
for group in groups:
    for k, r in enumerate(group):
        angle = 2 * math.pi * k / len(group)
        spread = SPREAD_PX if len(group) > 1 else 0
        r["dx"], r["dy"] = round(spread * math.cos(angle)), round(spread * math.sin(angle))

e = html.escape


def site_link(url):
    if not url:
        return "&nbsp;"
    label = url.split("//")[-1].removeprefix("www.").split("/")[0]  # the domain only, so the column stays narrow
    return f'<a href="{e(url)}" target="_blank" rel="noopener">{e(label)}</a>'


table_rows = []
for r in rows:
    # Without a website there was nothing to write a description from, which is the more useful thing to say.
    remark = e(r["remark"]) if r["remark"] else "<i>Geen beschrijving.</i>" if r["site"] else "<i>Geen website.</i>"
    region_cell = ""
    if SHOWS_REGIONS:
        region_cell = (f'<td class="region-link"><a href="{link(PAGE, r["regionPage"])}">{e(r["region"])}</a></td>'
                       if r["regionPage"] else f"<td>{e(r['region'])}</td>")
    number_cell = ""
    if COUNTRY.has_fotobond:
        number_cell = f'<td class="num">{r["number"]:04d}</td>' if r["number"] else '<td class="num"></td>'
    table_rows.append(f"""<tr>
<td class="name">{e(r['name'])}</td>
<td>{e(r['town'])}</td>
{region_cell}
<td>{site_link(r['site'])}</td>
{number_cell}
<td>{remark}</td>
<td class="note">{e(r['note'])}</td>
</tr>""")

# Only the statuses that occur on this page, in the order of STATUS, with one entry for both ghosts. A ghost club's own
# label is in its pop-up text and the Opmerking column.
used = {r["status"] for r in rows}
entries = {}  # legend label: the status whose dot it shows
for key, (label, _) in STATUS.items():
    if key in used:
        entries.setdefault(GHOST_LEGEND if key in GHOSTS else label, key)
# Where the pins show the region's number, the legend's dot does too.
pin_texts = {r.file: r.number.lstrip("0") for r in COUNTRY.regions if r.number} if NUMBERED_PINS else {}
# On a country's page, a region's entry links to the region's page, if it has one. Other entries are plain text.
legend_pages = {r.file: COUNTRY.page_of(r) for r in COUNTRY.regions if COUNTRY.page_of(r)} if SHOWS_REGIONS else {}


def legend_entry(key, label):
    dot = f'<span class="dot s-{key}{" num" if key in pin_texts else ""}">{pin_texts.get(key, "")}</span>'
    text = (f'<a href="{link(PAGE, legend_pages[key])}">{dot}<span class="label">{e(label)}</span></a>'
            if key in legend_pages else dot + e(label))
    return f'<span class="legend{" ghost-entry" if key in GHOSTS else ""}">{text}</span>'


legend = "".join(legend_entry(key, label) for label, key in entries.items())
status_css = "\n".join(f"  .s-{key} {{ {css} }}" for key, (_, css) in STATUS.items())
if not COUNTRY.has_fotobond:
    membership = ""
elif members:
    membership = f", waarvan {members} lid van de Fotobond"
else:
    membership = "; geen ervan is lid van de Fotobond"
map_height = COUNTRY.map_height if COUNTRY_PAGE else 520
# The path to this page. A page links to the pages above it, and a country's page to those of its regions, but never to
# a page at its own level: the reader goes from one country or region to the next via the page above them.
path = f'<a href="{link(PAGE, "index.html")}">&larr; Alle landen</a>'
if not COUNTRY_PAGE:
    path += f' &rsaquo; <a href="{link(PAGE, COUNTRY.page)}">{e(COUNTRY.name)}</a>'
# A country's page has up to three parts, with links to them at the top, since the map is tall and the list long.
regions = region_section(COUNTRY, club_entries) if COUNTRY_PAGE else ""
list_heading = f"Alle {COUNTRY.adjective} clubs" if COUNTRY_PAGE else "De clubs"
jumps = " &nbsp;·&nbsp; ".join(
    ['<a href="#kaart">Kaart</a>']
    + ([f'<a href="#regions">Per {COUNTRY.region_word}</a>'] if regions else [])
    + [f'<a href="#list">{list_heading}</a>'])
jump_line = f'<p class="help">{jumps}</p>\n' if COUNTRY_PAGE else ""
region_header = f"<th>{COUNTRY.region_word.capitalize()}</th>" if SHOWS_REGIONS else ""
number_header = "<th>Fotobond-nr.</th>" if COUNTRY.has_fotobond else ""
if ghosts == 1:
    ghost_text = (" Daarnaast staat er 1 club bij die (mogelijk) niet meer actief is: op de kaart een gestippelde"
                  " cirkel. Klopt dat niet, laat het ons dan weten.")
elif ghosts:
    ghost_text = (f" Daarnaast staan er {ghosts} clubs bij die (mogelijk) niet meer actief zijn: op de kaart een"
                  " gestippelde cirkel. Klopt dat niet, laat het ons dan weten.")
else:
    ghost_text = ""

page = f"""<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(HEADING)}</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
  :root {{ --text: #222; --muted: #555; --line: #ccc; --bg: #fff; }}
  body {{ margin: 0 auto; max-width: 1200px; padding: 16px; background: var(--bg); color: var(--text);
         font: 17px/1.45 -apple-system, "Helvetica Neue", Arial, sans-serif; }}
  h1 {{ font-size: 26px; margin: 8px 0; }}
  h2 {{ font-size: 21px; margin: 32px 0 8px; }}
  p {{ max-width: 46em; }}
  #map {{ height: {map_height}px; border: 1px solid var(--line); border-radius: 6px; margin: 12px 0; }}
  .legend {{ display: inline-block; margin: 0 18px 6px 0; }}
  .dot {{ display: inline-block; width: 14px; height: 14px; border-radius: 50%; margin-right: 6px;
          vertical-align: -1px; border: 1px solid #0006; box-sizing: border-box; }}
  .scroll {{ overflow-x: auto; }}
  table {{ border-collapse: collapse; width: 100%; }}
  th, td {{ text-align: left; vertical-align: top; padding: 7px 8px; border-bottom: 1px solid var(--line); }}
  th {{ font-weight: 600; }}
  td.name {{ font-weight: 600; }}
  td.num {{ font-variant-numeric: tabular-nums; }}
  td.note {{ color: var(--muted); font-size: 15px; }}
  a {{ color: #0057A0; }}
  td a {{ overflow-wrap: anywhere; }}
  .pin {{ border-radius: 50%; border: 1px solid #000; opacity: 0.9; box-sizing: border-box; color: #000;
         font: 700 10px/16px -apple-system, "Helvetica Neue", Arial, sans-serif; text-align: center; }}
  .dot.num {{ width: 22px; height: 22px; font: 700 11px/20px -apple-system, "Helvetica Neue", Arial, sans-serif;
             text-align: center; vertical-align: -5px; }}
  .hide-notes .note {{ display: none; }}
  .legend-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(195px, 1fr)); gap: 6px 12px; margin: 8px 0; }}
  /* On a wide screen the six columns are as wide as their names need, so the longest name stays on one line. */
  @media (min-width: 1100px) {{ .legend-grid {{ grid-template-columns: repeat(6, auto); }} }}
  .legend-grid .legend, .legend-grid .legend a {{ display: flex; align-items: center; margin: 0; }}
  /* Only the label is underlined, not the number in the dot. */
  .legend a {{ text-decoration: none; }}
  .legend .label {{ text-decoration: underline; }}
  .legend-grid .dot {{ flex: none; }}
  .legend-grid .ghost-entry {{ grid-column: span 2; white-space: nowrap; }}
  .legend-grid .dot {{ width: 22px; height: 22px; }}
  td.region-link {{ white-space: nowrap; }}
  p.toggle {{ text-align: right; max-width: none; }}
{status_css}
  .leaflet-popup-content {{ font-size: 15px; }}
  p.help {{ color: var(--muted); font-size: 15px; margin-top: 0; }}
{REGION_TABLE_CSS if regions else ''}{FOOTER_CSS}{BANNER_CSS}</style>
<noscript><style>.hide-notes .note {{ display: table-cell; }}</style></noscript>
</head>
<body>
<p class="help">{path}</p>
<h1>{e(HEADING)}</h1>
{jump_line}<p>De {active} actieve clubs zoals ze nu in Photo Club Hub staan{membership}.{ghost_text} Ga met de muis over een markering (of tik erop) voor de naam en de bijzonderheden van de club. Een klik op een markering laat ook de website zien.</p>
<div id="kaart" class="{"legend-grid" if NUMBERED_PINS else ""}">{legend}</div>
<div id="map"></div>
<p class="help"><b>De kaart bedienen:</b> sleep met de muis om de kaart te verschuiven, en zoom in en uit met het scrollwiel of met de knoppen + en - linksboven. Met een trackpad gaat het met twee vingers. Of klik eerst op de kaart: dan verschuiven de pijltjestoetsen de kaart, en zoomen de toetsen + en - in en uit.</p>

{regions}<h2 id="list">{list_heading}</h2>
<p>Naam en plaats zijn het belangrijkst om te controleren: samen bepalen ze welke club het is. Markering, bijzonderheden en website kunnen altijd nog veranderen.</p>
<p class="help">Onze aantekeningen bij clubs staan in de kolom Opmerking. Die is standaard verborgen; <a href="#toggle">zet hem onderaan de pagina aan</a>.</p>
<div class="scroll hide-notes" id="table-wrap"><table>
<tr><th>Club</th><th>Plaats</th>{region_header}<th>Website</th>{number_header}<th>Bijzonderheden</th><th class="note">Opmerking</th></tr>
{''.join(table_rows)}
</table></div>
<p class="help toggle" id="toggle"><label><input type="checkbox" id="show-notes"> Toon de Opmerkingen kolom</label></p>

<script>
const clubs = {json.dumps(rows, ensure_ascii=False)};
const showMembership = {'true' if MEMBERSHIP_IN_POPUPS else 'false'};
const map = L.map('map');
L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
  maxZoom: 18, attribution: '&copy; OpenStreetMap-bijdragers'
}}).addTo(map);
const esc = s => s.replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[c]);
const bounds = [];
for (const c of clubs) {{
  const icon = L.divIcon({{
    className: 'pin s-' + c.status, html: c.pin, iconSize: [18, 18],
    iconAnchor: [9 - c.dx, 9 - c.dy], tooltipAnchor: [c.dx, c.dy - 9], popupAnchor: [c.dx, c.dy - 9]
  }});
  // A ghost (a club that stopped or may have) lies under the other pins, so it never hides an active club.
  const m = L.marker([c.lat, c.lon], {{icon, keyboard: false, zIndexOffset: c.ghost ? -1000 : 0}}).addTo(map);
  const desc = (c.remark ? esc(c.remark) : c.site ? '<i>Geen beschrijving.</i>' : '<i>Geen website.</i>')
    + (c.ghost ? '<br><i>' + esc(c.ghost) + '</i>' : '');
  const member = showMembership ? '<br><i>' + (c.number ? 'Lid van Fotobond' : 'Geen lid van Fotobond') + '</i>' : '';
  m.bindTooltip('<b>' + esc(c.name) + '</b>, ' + esc(c.town) + member + '<br>' + desc, {{maxWidth: 280, direction: 'top'}});
  const site = c.site ? '<br><a href="' + esc(c.site) + '" target="_blank" rel="noopener">' + esc(c.site.replace(/^https?:\\/\\/(www\\.)?/, '').replace(/\\/$/, '')) + '</a>' : '';
  m.bindPopup('<b>' + esc(c.name) + '</b><br>' + esc(c.town) + member + site + '<br><br>' + desc);
  bounds.push([c.lat, c.lon]);
}}
map.fitBounds(bounds, {{padding: [30, 30]}});
// The Opmerking column is hidden until the reader switches it on. A browser may restore the checkbox after a reload,
// so the column follows the checkbox rather than assuming it is off.
const showNotes = document.getElementById('show-notes');
const syncNotes = () => document.getElementById('table-wrap').classList.toggle('hide-notes', !showNotes.checked);
showNotes.addEventListener('change', syncNotes);
syncNotes();
</script>
{footer_html()}{BANNER_HTML}</body>
</html>
"""

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(page, encoding="utf-8")
print(f"{active} active clubs ({members} Fotobond), {ghosts} stopped or possibly stopped, written to {OUTPUT}")
