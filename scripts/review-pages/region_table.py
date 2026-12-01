# Created by Claude Code (guided by Peter van den Hamer) on 30/11/2026.

"""The section of a country's page that has one row per region (such as an afdeling) with its club counts, for
review-page.py. A region with its own page is linked. For a Fotobond country the section also shows the Fotobond clubs,
in the table and in a bar chart, with notes on how to read them.

There is no column with the date of each region's page: it would be out of date as soon as that page is rebuilt without
the country's. The date is in the footer of every page.
"""

import html

from countries import counts, join, link

e = html.escape

# Same colors as the map pins on the afdeling pages (Okabe-Ito, safe for color blindness).
FOTOBOND_COLOR, OTHER_COLOR = "#009E73", "#E69F00"


def chart(country, bars):
    """An inline SVG with one stacked bar per region of a Fotobond country: Fotobond clubs at the bottom, the other clubs
    on top, so the bar's height is the region's total and the green part shows the Fotobond share. Hovering a bar shows
    its numbers; the table below the chart holds them all."""
    width, height, left, top, bottom = 800, 250, 34, 10, 26
    plot_w, plot_h = width - left, height - top - bottom
    step = 20
    y_max = -(-max(n for _, _, _, n in bars) // step) * step  # rounded up to a gridline
    y = lambda count: top + plot_h * (1 - count / y_max)
    slot = plot_w / len(bars)
    bar_w = slot * 0.6
    gap, radius = 2, 4  # a 2px gap between the two parts; rounded top on the topmost part

    def part(x, y_bottom, y_top, color, rounded):
        if y_bottom - y_top <= 0:
            return ""
        r = min(radius, y_bottom - y_top) if rounded else 0
        return (f'<path fill="{color}" d="M{x:.1f},{y_bottom:.1f} V{y_top + r:.1f} Q{x:.1f},{y_top:.1f} '
                f'{x + r:.1f},{y_top:.1f} H{x + bar_w - r:.1f} Q{x + bar_w:.1f},{y_top:.1f} {x + bar_w:.1f},'
                f'{y_top + r:.1f} V{y_bottom:.1f} Z"/>')

    out = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Clubs per {country.region_word}, met het deel '
           f'dat lid is van de Fotobond; de getallen staan ook in de tabel"'
           ' style="width: 100%; height: auto; margin: 4px 0 16px;">']
    for count in range(0, y_max + 1, step):
        out.append(f'<line x1="{left}" x2="{width}" y1="{y(count):.1f}" y2="{y(count):.1f}" stroke="#e3e3e3"/>'
                   f'<text x="{left - 6}" y="{y(count) + 4:.1f}" text-anchor="end">{count}</text>')
    for k, (number, name, fb, n) in enumerate(bars):
        x = left + k * slot + (slot - bar_w) / 2
        base, green_top = y(0), y(fb)
        tip = f"{number} {name}: {n} clubs, waarvan {share(fb, n)} bij de Fotobond"
        out.append(f'<g><title>{e(tip)}</title>'
                   # the whole column is the hover target, so a short bar is as easy to hover as a tall one
                   f'<rect x="{left + k * slot:.1f}" y="{top}" width="{slot:.1f}" height="{plot_h}"'
                   f' fill="transparent"/>'
                   + part(x, base, green_top, FOTOBOND_COLOR, fb == n)
                   + part(x, green_top - (gap if fb else 0), y(n), OTHER_COLOR, True)
                   + f'<text x="{x + bar_w / 2:.1f}" y="{height - 8}" text-anchor="middle">{number}</text></g>')
    out.append("</svg>")
    return "".join(out)


def share(fb, n):
    """A Fotobond count with its share of the clubs, e.g. 6 (38%), to show the ratio at a glance."""
    return f"{fb} ({round(100 * fb / n)}%)" if n else f"{fb}"


REGION_TABLE_CSS = """
  .regions { max-width: 900px; }
  .regions .muted { color: var(--muted); }
  .regions svg text { font-size: 13px; fill: var(--muted); font-variant-numeric: tabular-nums; }
  .regions .dot { width: 13px; height: 13px; border: none; border-radius: 3px; }
  .regions .legend { font-size: 15px; }
  .regions tr.total td { font-weight: 600; border-bottom: none; }
  ul.help { color: var(--muted); font-size: 15px; padding-left: 1.2em; max-width: 46em; }
  ul.help li { margin-bottom: 4px; }
"""


def region_section(country, clubs):
    """The section as HTML; `clubs` are the country's (region, club) pairs. A country without regions has none."""
    if not country.regions:
        return ""

    def row(number, name, fb, n, css=""):
        cells = ([f'<td class="num">{number}</td>'] if country.numbered_regions else []) + [f"<td>{name}</td>"]
        if country.has_fotobond:
            cells.append(f'<td class="num">{share(fb, n)}</td>')
        return f'<tr{css}>{"".join(cells)}<td class="num">{n}</td></tr>\n'

    rows, bars = [], []
    for region in country.regions:
        fb, n = counts(c for r, c in clubs if r == region)
        path = country.page_of(region)
        name = f'<a href="{link(country.page, path)}">{e(region.name)}</a>' if path else e(region.name)
        rows.append(row(region.number, name, fb, n))
        if region.number:
            bars.append((region.number, region.name, fb, n))
    fb, n = counts(c for r, c in clubs if r is None)
    if n:  # without this row, the rows wouldn't add up to the total
        rows.append(row("", f'<span class="muted">Zonder {country.region_word}</span>', fb, n))
    rows.append(row("", "Totaal", *counts(c for _, c in clubs), ' class="total"'))

    header = ("<th>Nr.</th>" if country.numbered_regions else "") + f"<th>{country.region_word.capitalize()}</th>"
    legend_and_chart = notes = ""
    if country.has_fotobond:
        header += "<th>Fotobond-clubs</th>"
        legend_and_chart = f"""<div><span class="legend"><span class="dot" style="background: {FOTOBOND_COLOR}"></span>Fotobond-clubs</span><span
class="legend"><span class="dot" style="background: {OTHER_COLOR}"></span>Andere clubs</span></div>
{chart(country, bars)}
"""
        reviewed = f"""
<li>De oranje delen zijn zo volledig als ons zoeken tot nu toe; {country.region_words[1]} die al een controleronde hadden
({join(country.reviewed)}) zijn vollediger. Daardoor kan het werkelijke deel Fotobond-clubs lager zijn dan het
percentage.</li>""" if country.reviewed else ""
        notes = f"""<ul class="help">
<li>"Fotobond-clubs" zijn clubs met een Fotobond-nummer; de andere clubs zijn niet aangesloten bij de Fotobond.</li>
<li>Het percentage is het deel Fotobond-clubs van de clubs in die {country.region_word}, of bij het totaal van alle
clubs.</li>{reviewed}
<li>De persoonlijke leden van een {country.region_word} staan erbij als één groep, net als in de apps.</li>
<li>De getallen gaan over actieve clubs.</li>
</ul>
"""
    return f"""<div class="regions">
<h2 id="regions">Per {country.region_word}</h2>
{legend_and_chart}<div class="scroll"><table>
<tr>{header}<th>Clubs totaal</th></tr>
{"".join(rows)}</table></div>
{notes}</div>
"""
