#!/usr/bin/env python3
# Created by Claude Code (guided by Peter van den Hamer) on 19/10/2026.

"""Build a review page (map + table) of the clubs of one Fotobond afdeling, for the afdeling's contact (Data#68), or
of the Belgian clubs.

Usage: python3 review-page.py <afdeling>      e.g. python3 review-page.py 06
       python3 review-page.py BE              for Belgium
Reads clubsNL<afdeling>.level1.json (or clubsBE.level1.json) from the iOS repo's working tree, which should match what
is live on GitHub main, so the page shows what the reader sees in the apps.
Writes one self-contained HTML file into ~/Desktop/review, which mirrors fcdegender.nl/hub/review, at the same path
as online: afd<afdeling>/afdeling<afdeling>.html, or belgie/belgie.html.
The texts on the page are Dutch, because the reader is Dutch.

Generalized from review-page-03.py, which also compared a search draft against the file. Here the review comes
after the data went live, so the page shows only the file.
"""

import datetime
import html
import json
import math
import sys
from pathlib import Path

from banner import BANNER_CSS, BANNER_HTML
from footer import FOOTER_CSS, footer_html
from status import status, status_entry
from level1_clubs import clubs_with_sources

# afdeling: name as the Fotobond writes it. All 16 afdelingen; there is no afdeling 13. index-page.py reads this, and
# BELGIUM below, from this file.
AFDELINGEN = {
    "01": "Groningen",
    "02": "Friesland",
    "03": "Drenthe-Vechtdal",
    "04": "Transijssel",
    "05": "Twente",
    "06": "Gelderland Zuid",
    "07": "Utrecht-'t Gooi",
    "08": "Noord-Holland Noord",
    "09": "Kennemerland",
    "10": "Amsterdam",
    "11": "Zuid-Holland Noord",
    "12": "Zuid-Holland Zuid",
    "14": "Zeeland",
    "15": "Brabant West",
    "16": "Brabant Oost",
    "17": "Limburg",
}
# Belgium has no afdelingen, so its page is named after the country, not like an afdeling's page: this is its folder
# and file name. It has no Fotobond colors or numbers, since Belgian clubs can't be members.
BELGIUM = "belgie"

if len(sys.argv) != 2 or sys.argv[1] not in [*AFDELINGEN, "BE"]:
    sys.exit(f"Usage: python3 review-page.py <afdeling>, one of {', '.join(AFDELINGEN)}, or BE for Belgium")

KEY = sys.argv[1]  # the afdeling's number, or BE; it also keys NOTES and DOUBTS
IS_BELGIUM = KEY == "BE"
JSON_DIR = Path.home() / "Developer/Xcode projects/SwiftUI/Photo Club Hub/JSON"
SITE = Path.home() / "Desktop/review"  # mirrors fcdegender.nl/hub/review, so it can be uploaded as one tree
if IS_BELGIUM:
    SOURCE = JSON_DIR / "clubsBE.level1.json"
    OUTPUT = SITE / f"{BELGIUM}/{BELGIUM}.html"
    HEADING = "Fotoclubs in België"
else:
    SOURCE = JSON_DIR / f"clubsNL{KEY}.level1.json"
    OUTPUT = SITE / f"afd{KEY}/afdeling{KEY}.html"
    HEADING = f"Fotoclubs in afdeling {KEY}, {AFDELINGEN[KEY]}"

# Short notes per club, keyed by page (afdeling or BE) and then by nickName (unique across all files): mostly how its
# name or town was chosen, because fullName and town identify a club and are costly to change later.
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

GHOST_CSS = "background: rgba(255, 255, 255, 0.75); border: 3px dotted #000;"

# Each Belgian province has its own Level 1 file, included from clubsBE, and Brussels (a region, not a province) has
# one too. On the Belgian page a club's color and its "Regio" column come from that file. Key: file name; value: the
# key of its entry in STATUS, and the region's name as the column shows it. A club in clubsBE itself, or in a file not
# listed here, gets the plain "belgian" color and an empty column.
REGIONS = {
    "clubsBE-Antwerpen.level1.json": ("be-antwerpen", "Antwerpen"),
    "clubsBE-OostVlaanderen.level1.json": ("be-oostvlaanderen", "Oost-Vlaanderen"),
    "clubsBE-WestVlaanderen.level1.json": ("be-westvlaanderen", "West-Vlaanderen"),
    "clubsBE-Limburg.level1.json": ("be-limburg", "Limburg"),
    "clubsBE-VlaamsBrabant.level1.json": ("be-vlaamsbrabant", "Vlaams-Brabant"),
    "clubsBE-Brussel.level1.json": ("be-brussel", "Brussel"),
}

# key: (label, CSS for the map pin and the legend dot); colors from the Okabe-Ito palette, safe for color blindness.
# This is also the legend's order, most important first. Which status a club gets is decided in row().
# The Belgian regions avoid orange, which means "not a Fotobond member" on the Dutch pages. Green is used for one
# region anyway: six colors are needed, and the Belgian page has no Fotobond legend to confuse it with.
# The regions are listed from west to east, so the legend reads like the map. That order describes Belgium, not the
# clubs, so it is fixed here; Vlaams-Brabant comes before Antwerpen because its center lies slightly further west.
STATUS = {
    "fotobond": ("Lid van de Fotobond", "background: #009E73;"),
    "other": ("Geen lid van de Fotobond", "background: #E69F00;"),
    "be-westvlaanderen": ("West-Vlaanderen", "background: #009E73;"),
    "be-oostvlaanderen": ("Oost-Vlaanderen", "background: #56B4E9;"),
    "be-brussel": ("Brussel", "background: #D55E00;"),
    "be-vlaamsbrabant": ("Vlaams-Brabant", "background: #CC79A7;"),
    "be-antwerpen": ("Antwerpen", "background: #0072B2;"),
    "be-limburg": ("Limburg", "background: #F0E442;"),
    "belgian": ("Club in België", "background: #0072B2;"),  # blue, as the apps use for museums and unmarked pins
    "doubt": ("Twijfel: welke afdeling?", "background: #999999;"),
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


def row(club, source):
    """`source` is the name of the Level 1 file the club is in; on the Belgian page it decides the region."""
    i, o = club["idPlus"], club.get("optional", {})
    number = o.get("nlSpecific", {}).get("fotobondNumber")
    ghost = ghost_note(club)
    doubt = DOUBTS.get(KEY, {}).get(i["nickName"], "")
    note = " ".join(n for n in (ghost, NOTES.get(KEY, {}).get(i["nickName"], ""), doubt) if n)
    region_key, region = REGIONS.get(source, ("belgian", ""))
    return {
        "name": i["fullName"], "town": i["town"], "region": region if IS_BELGIUM else "",
        "lat": club["coordinates"]["latitude"], "lon": club["coordinates"]["longitude"],
        "site": o.get("website", ""), "number": number, "remark": remark_nl(club), "note": note, "ghost": ghost,
        # the first that applies wins: inactive or possiblyInactive, doubt, then a Belgian region, fotobond or other
        "status": (status(club) if ghost else "doubt" if doubt else region_key if IS_BELGIUM
                   else "fotobond" if number else "other"),
    }


# The afdeling's personal members (nickName Persoonlijk<NN>) are listed as one pseudo-club, as in the apps.
# A rejected club (not in scope, such as an art circle) is left out, as the apps never show it. It is named on stderr,
# so it doesn't go missing without a word.
pairs = clubs_with_sources(SOURCE)
clubs = [club for _, club in pairs]
for club in clubs:
    if status(club) == "rejected":
        print(f"Note: {club['idPlus']['fullName']} is rejected, so it is not on the page", file=sys.stderr)
rows = sorted((row(c, source) for source, c in pairs if status(c) != "rejected"),
              key=lambda r: (r["town"].casefold(), r["name"].casefold()))
# The counts in the intro are of the active clubs, as on the index page; clubs that stopped or may have get a sentence
# of their own.
ghosts = sum(1 for r in rows if r["ghost"])
active = len(rows) - ghosts
members = sum(1 for r in rows if r["number"] and not r["ghost"])

# A note or doubt whose club isn't in this file would silently go missing, for example after the club moved to another
# afdeling or got another nickName.
nick_names = {c["idPlus"]["nickName"] for c in clubs}
for table in (NOTES, DOUBTS):
    for nick_name in table.get(KEY, {}).keys() - nick_names:
        print(f"Warning: {nick_name} has an entry for {KEY} but is not in {SOURCE.name}", file=sys.stderr)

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
    table_rows.append(f"""<tr>
<td class="name">{e(r['name'])}</td>
<td>{e(r['town'])}</td>
{f"<td>{e(r['region'])}</td>" if IS_BELGIUM else ""}
<td>{site_link(r['site'])}</td>
{"" if IS_BELGIUM else f'<td class="num">{r["number"]:04d}</td>' if r["number"] else '<td class="num"></td>'}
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
legend = "".join(f'<span class="legend"><span class="dot s-{key}"></span>{e(label)}</span>'
                 for label, key in entries.items())
status_css = "\n".join(f"  .s-{key} {{ {css} }}" for key, (_, css) in STATUS.items())
if IS_BELGIUM:
    membership = ""
elif members:
    membership = f", waarvan {members} lid van de Fotobond"
else:
    membership = "; geen ervan is lid van de Fotobond"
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
  #map {{ height: 520px; border: 1px solid var(--line); border-radius: 6px; margin: 12px 0; }}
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
  .pin {{ border-radius: 50%; border: 1px solid #000; opacity: 0.9; box-sizing: border-box; }}
{status_css}
  .leaflet-popup-content {{ font-size: 15px; }}
  p.help {{ color: var(--muted); font-size: 15px; margin-top: 0; }}
{FOOTER_CSS}{BANNER_CSS}</style>
</head>
<body>
<p class="help"><a href="../index.html">&larr; Overzicht per afdeling</a> &nbsp;·&nbsp; <a href="../clubs.html">Alle clubs, met onderwerpen</a></p>
<h1>{e(HEADING)}</h1>
<p>De {active} actieve clubs zoals ze nu in Photo Club Hub staan{membership}.{ghost_text} Ga met de muis over een markering (of tik erop) voor de naam en de korte beschrijving van de club. Een klik op een markering laat ook de website zien.</p>
<div>{legend}</div>
<div id="map"></div>
<p class="help"><b>De kaart bedienen:</b> sleep met de muis om de kaart te verschuiven, en zoom in en uit met het scrollwiel of met de knoppen + en - linksboven. Met een trackpad gaat het met twee vingers. Of klik eerst op de kaart: dan verschuiven de pijltjestoetsen de kaart, en zoomen de toetsen + en - in en uit.</p>

<h2>De clubs</h2>
<p>Naam en plaats zijn het belangrijkst om te controleren: samen bepalen ze welke club het is. Markering, beschrijving en website kunnen altijd nog veranderen.</p>
<div class="scroll"><table>
<tr><th>Club</th><th>Plaats</th>{"<th>Regio</th>" if IS_BELGIUM else ""}<th>Website</th>{"" if IS_BELGIUM else "<th>Fotobond-nr.</th>"}<th>Beschrijving</th><th>Opmerking</th></tr>
{''.join(table_rows)}
</table></div>

<script>
const clubs = {json.dumps(rows, ensure_ascii=False)};
const map = L.map('map');
L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
  maxZoom: 18, attribution: '&copy; OpenStreetMap-bijdragers'
}}).addTo(map);
const esc = s => s.replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[c]);
const bounds = [];
for (const c of clubs) {{
  const icon = L.divIcon({{
    className: 'pin s-' + c.status, html: '', iconSize: [18, 18],
    iconAnchor: [9 - c.dx, 9 - c.dy], tooltipAnchor: [c.dx, c.dy - 9], popupAnchor: [c.dx, c.dy - 9]
  }});
  // A ghost (a club that stopped or may have) lies under the other pins, so it never hides an active club.
  const m = L.marker([c.lat, c.lon], {{icon, keyboard: false, zIndexOffset: c.ghost ? -1000 : 0}}).addTo(map);
  const desc = (c.remark ? esc(c.remark) : c.site ? '<i>Geen beschrijving.</i>' : '<i>Geen website.</i>')
    + (c.ghost ? '<br><i>' + esc(c.ghost) + '</i>' : '');
  m.bindTooltip('<b>' + esc(c.name) + '</b>, ' + esc(c.town) + '<br>' + desc, {{maxWidth: 280, direction: 'top'}});
  const site = c.site ? '<br><a href="' + esc(c.site) + '" target="_blank" rel="noopener">' + esc(c.site.replace(/^https?:\\/\\/(www\\.)?/, '').replace(/\\/$/, '')) + '</a>' : '';
  m.bindPopup('<b>' + esc(c.name) + '</b><br>' + esc(c.town) + site + '<br><br>' + desc);
  bounds.push([c.lat, c.lon]);
}}
map.fitBounds(bounds, {{padding: [30, 30]}});
</script>
{footer_html()}{BANNER_HTML}</body>
</html>
"""

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(page, encoding="utf-8")
print(f"{active} active clubs ({members} Fotobond), {ghosts} stopped or possibly stopped, written to {OUTPUT}")
