# Review pages for Fotobond afdelingen

Three Python scripts that build the web pages on which the contact person of a Fotobond afdeling checks the clubs of
that afdeling (Data#68, Data#77). For now, the same scripts also build one page for the Belgian clubs.
Each page is a single HTML file, written into `~/Desktop/review/`. That folder has the same layout and file names as
`fcdegender.nl/hub/review/` on the website, so the whole folder can be uploaded over FTP in one go.

This README is for whoever runs the scripts. The pages themselves are in Dutch, because their readers, the afdeling
contacts, are Dutch. Dutch words in quotes below are text as it appears on a page, with an English gloss the first
time.

| Script | Usage (from this folder) | Writes |
|---|---|---|
| `review-page.py` | `python3 review-page.py <NN>`, e.g. `06` | `afd<NN>/afdeling<NN>.html`: map and table of the clubs of afdeling `<NN>` |
| `review-page.py` | `python3 review-page.py BE` | `belgie/belgie.html`: map and table of the Belgian clubs |
| `index-page.py` | `python3 index-page.py` | `index.html`: the overview, with links to all 17 map pages (16 afdelingen and Belgium) and to `clubs.html`, the number of clubs per afdeling and how many of them are Fotobond clubs, and a bar chart with one bar per afdeling |
| `remarks-page.py` | `python3 remarks-page.py` | `clubs.html`: all active clubs in one list with their description, each tagged with topics that the reader can filter on |

The file names in the last column are inside `~/Desktop/review/` on the Mac, and inside `fcdegender.nl/hub/review/`
online. Run `index-page.py` last: its "Kaart bijgewerkt" (map updated) column shows the date each page was last
written.

Four more files are helpers that the three scripts share; they are not run on their own.
`status.py` decides whether a club is still active (see "Inactive and rejected clubs"), `level1_clubs.py` reads a club
list together with the lists it includes (see "Data source"), and `banner.py` and `footer.py` hold the banner and the
footer at the bottom of every page (see their own sections).

## Data source

The scripts read the same Level 1 files that the apps load: `clubsNL<NN>.level1.json` for each afdeling and
`clubsBE.level1.json` for Belgium. They don't use Level 2 files.

The scripts read the files from the copy of the iOS repo on this Mac
(`~/Developer/Xcode projects/SwiftUI/Photo Club Hub/JSON/`), as they are on disk, including any changes not yet
committed. Before a page goes online, that copy should match GitHub `main`, which is what the apps load.
The paths deliberately follow one person's folder layout: these are personal tools, not part of building the apps.

A club list can name other club lists in `level1URLIncludes`. The apps then load those lists as well, and so do the
scripts: `clubsBE.level1.json` includes one file per Belgian province and one for Brussels (`clubsBE-Antwerpen`,
`clubsBE-OostVlaanderen`, `clubsBE-WestVlaanderen`, `clubsBE-Limburg`, `clubsBE-VlaamsBrabant`, `clubsBE-Brussel`), so
the Belgian page and its counts cover the clubs of all of them. `level1_clubs.py` also tells the Belgian page which
file each club came from. It looks for each included file by its name in the same folder on the Mac, rather
than downloading it from GitHub, so the pages show the local copy throughout. If an included file isn't there, the
script stops with a message, rather than build a page that quietly lacks that file's clubs.

## The pages

`AFDELINGEN` in `review-page.py` lists all 16 afdelingen (there is no afdeling 13), each with its number and its name
as the Fotobond writes it. `BELGIUM` holds the folder and file name of the Belgian page.
`index-page.py` reads both from `review-page.py`, so they are written down in only one place.

Belgium has no afdelingen (not in Photo Club Hub, at least not yet), so its page is named after the country.
Belgian clubs can't be Fotobond members, so the page has no Fotobond colors, column or count. Instead, a club's color
and its "Regio" column show the province (or Brussels) whose file it is in. `REGIONS` in `review-page.py` links each
file to its region; add a line there when a Belgian file is added. A club in `clubsBE` itself, or in a file missing
from `REGIONS`, gets the plain Belgian blue and an empty "Regio".

A page can have notes and doubts about some of its clubs. They are kept in two lists in `review-page.py`, `NOTES` and
`DOUBTS`. Both are grouped first by page (the afdeling number, or `BE`), then by the club's `nickName`.

- `NOTES` fills the "Opmerking" (note) column: why a name or town was chosen, for instance. These notes are not in the
  JSON and not shown in the apps.
- `DOUBTS` lists clubs whose afdeling is uncertain. They get a grey marker, and the question goes into the "Opmerking"
  column. The list is empty when nothing is in doubt.
- When a club moves to another afdeling or gets another `nickName`, move or rename its entries too, or they quietly
  disappear from the page. `review-page.py` prints a warning for every entry whose club is not in the page's file.

The map markers use colors from the Okabe-Ito palette, which people with color blindness can tell apart: green for a
Fotobond club, orange for another club, grey for a club whose afdeling is in doubt. On the Belgian page each region
has its own color, listed in the legend from west to east: green West-Vlaanderen, sky blue Oost-Vlaanderen,
vermillion Brussel, reddish purple Vlaams-Brabant, blue Antwerpen, yellow Limburg. That order is fixed in `STATUS`,
because it describes Belgium, not the clubs. Orange is not used there, since it means "not a Fotobond member" on the
Dutch pages; green is, because six colors are needed and the Belgian page has no Fotobond legend.
A club that stopped, or may have, is a dotted ring instead (see "Inactive and rejected clubs").
The legend above the map shows only the kinds of marker that occur on that page.

## Banner

At the bottom of every page is a banner that stays in place while the reader scrolls. It comes from `banner.py` and
looks like the menu bar on the Photo Club Hub website (the pages that the HTML app generates), so a reader can go on
from the review pages to the main site: "Fotoclubs", "Fotomusea", "Expertises" and "Documentatie".

- It is a simple copy of `SiteNavigationBar` in the HTML app, written in plain CSS rather than with the app's Bootstrap
  styling, because Bootstrap would change the look of the whole review page. The "Documentatie" menu is an HTML
  `<details>` element, so it opens without JavaScript.
- Nothing keeps the copy in step with the original: when the website's menu changes, please change `banner.py` too.
- Its links and its icon use full web addresses (`https://www.fcdegender.nl/hub/...`), so the banner also works on a
  page opened from `~/Desktop/review/` before it is uploaded.

## Footer

Just above the banner, every page says when it was generated. The sentence comes from `footer.py` (Project#28), in
the same words and date format as on the website's pages:
"Deze pagina is onderdeel van het Fotoclub Hub netwerk en is gegenereerd op 16 nov 2026, 22:51 GMT+1." (This page is
part of the Fotoclub Hub network and was generated on ...)

- This is the time the page was generated, not the time the club data last changed: regenerating a page gives it a new
  time, even when nothing else changed. A reader can tell from the page alone that later changes in the apps are not
  on it.
- It copies `FooterText` in the HTML app, which has Apple's `Date.FormatStyle` write the time in Dutch. `footer.py`
  builds the same text in plain Python, so the result doesn't depend on the Mac's language settings.
  When the website's wording or date format changes, please change `footer.py` too.
- Unlike the banner, the footer is printed: on paper, the date matters most.
- The "Kaart bijgewerkt" column of `index.html` shows the date each page's file was last changed on the Mac. Every page
  is written straight into `~/Desktop/review/`, where `index-page.py` looks, so that is the date in the page's footer.

## Inactive and rejected clubs

`status.py` decides whether a club is still active, by the same rule as the apps (Data#116). A club in the JSON can
have a logbook (`optional.logbook`): a list of dated entries by maintainers. An entry can give the club a `status`:
`active`, `inactive` (it stopped), `possiblyInactive` (it may have stopped) or `rejected` (see below).
The last entry in the list that has a `status` decides, whatever its date. A club without such an entry is `active`.

Mistakes in the logbook are printed in Terminal as warnings and otherwise ignored: a `status` with any other value, and
the old keys `isFormerClub` and `isFormerMuseum` that `status` replaced. Each warning is printed once per run.

- `review-page.py` does list an `inactive` or `possiblyInactive` club, because the afdeling contact is the person most
  likely to know whether it really stopped. On the map it is a "ghost": a dotted ring with a pale fill that lies under
  the other markers. Its label is "Niet meer actief" (no longer active) or "Mogelijk niet meer actief" (may no longer
  be active), the apps' own Dutch labels. The pages avoid "gestopt" (stopped), which next to the Fotobond labels could
  be read as having left the Fotobond.
  Both look the same, as in the apps, so they share one legend entry, "(Mogelijk) niet meer actief", which comes last.
  The "Opmerking" column, and the text that appears when the reader points at the marker, give the club's own label
  and the date of the deciding log entry. The introduction above the map counts only the active clubs, and adds one
  sentence about those that stopped or may have. The Fotobond number stays visible.
- A `rejected` club is out of scope, such as an art circle that is listed only so the club-list generator recognizes
  it. It is on no page and in no count, since the apps never show it. `review-page.py` names it in Terminal, so it
  doesn't go missing without a word.
- `index-page.py` counts only active clubs, and `remarks-page.py` lists only active clubs in `clubs.html`: these pages
  describe the clubs the apps show, and by default the apps hide the others. (The iOS app has a switch in the Settings
  tab to show inactive clubs as well.)
- The pages show the date of the deciding log entry, but not its text or author. This is about audience, not secrecy:
  the JSON is public on GitHub. Data#91 meant the logbook for maintainers (in editing software, and possibly in the
  HTML app), and its entries are working notes in English. To tell a contact in Dutch why we doubt a club still
  exists, add a sentence to that club's `NOTES` entry (the "Opmerking" column). Don't put it in the club's remark (the
  "Beschrijving" (description) column, which the apps show too): the remark describes the club itself.
- No page links to the addresses in `badWebsites`, the web addresses that a club list blocks on purpose: the scripts
  only read `website`.

## Cautions

- Running `review-page.py` overwrites that page's file in `~/Desktop/review/`.
  Don't run it as a test for an afdeling whose page is finished, unless that page is meant to be replaced.
- To test without touching `~/Desktop/review/`, run a script with `HOME` set to a scratch folder that holds a copy of
  `Developer/Xcode projects/SwiftUI/Photo Club Hub/JSON/`, for example `HOME=<scratch> python3 review-page.py 06`.
  The script then writes to that folder's `Desktop/review/` instead.
- Where the JSON lists an afdeling's personal members (Fotobond members who belong to no club; now in 03 and 16), they
  appear as one pseudo-club, as in the apps. It has a Fotobond number, so the afdeling's count of Fotobond clubs can be
  one higher than the Fotobond's own list of clubs.
- Regenerate `index.html` and `clubs.html` after any change to the data or to a page.
