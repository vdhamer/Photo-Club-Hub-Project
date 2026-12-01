# Review pages for photo clubs, per country and per region

Three Python scripts that build the web pages on which the contact person of a Fotobond afdeling checks the clubs of
that afdeling (Data#68, Data#77). The same scripts also build one page per Belgian region, and one per country, now for the
Netherlands and Belgium.
Each page is a single HTML file, written into `~/Desktop/review/`. That folder has the same layout and file names as
`fcdegender.nl/hub/review/` on the website, so the whole folder can be uploaded over FTP in one go.

This README is for whoever runs the scripts. The pages themselves are in Dutch, because their readers, the afdeling
contacts, are Dutch. Dutch words in quotes below are text as it appears on a page, with an English gloss the first
time.

| Script | Usage (from this folder) | Writes |
|---|---|---|
| `review-page.py` | `python3 review-page.py <NN>`, e.g. `06` | `nederland/afd<NN>/index.html`: map and table of the clubs of afdeling `<NN>` |
| `review-page.py` | `python3 review-page.py <key>`, e.g. `BE-Antwerpen` | `belgie/antwerpen/index.html`: the same for a region without a number; the key is its file name without `clubs` |
| `review-page.py` | `python3 review-page.py <code>`, e.g. `NL` or `BE` | the country's page, e.g. `nederland/index.html` or `belgie/index.html`: a map colored by region, a table of the regions, and a list of all clubs of that country |
| `index-page.py` | `python3 index-page.py` | `index.html`: one row per country, with its number of clubs and a link to its page, and a link to `clubs.html` |
| `remarks-page.py` | `python3 remarks-page.py` | `clubs.html`: all active clubs in one list with their description, each tagged with topics that the reader can filter on |

`build-all-pages.sh` runs all three for every page (see "Publishing the whole set").

The file names in the last column are inside `~/Desktop/review/` on the Mac, and inside `fcdegender.nl/hub/review/`
online. Run `index-page.py` last: its "Kaart bijgewerkt" (map updated) column shows the date each country's page was
last written.

Six more files are helpers that the three scripts share; they are not run on their own.
`countries.py` lists the countries and their regions (see "Countries and regions"), `region_table.py` makes the table
of regions on a country's page (see "A country's page"), `status.py` decides whether a club is still active (see
"Inactive and rejected clubs"), `level1_clubs.py` reads a club list together with the lists it includes (see "Data
source"), and `banner.py` and `footer.py` hold the banner and the footer at the bottom of every page (see their own
sections).

## Data source

The scripts read the same Level 1 files that the apps load: for each country `clubs<code>.level1.json`, with the files
it includes. They don't use Level 2 files.

The scripts read the files from the copy of the iOS repo on this Mac
(`~/Developer/Xcode projects/SwiftUI/Photo Club Hub/JSON/`), as they are on disk, including any changes not yet
committed. Before a page goes online, that copy should match GitHub `main`, which is what the apps load.
The paths deliberately follow one person's folder layout: these are personal tools, not part of building the apps.

A club list can name other club lists in `level1URLIncludes`. The apps then load those lists as well, and so do the
scripts: `clubsNL` includes one file per afdeling, and `clubsBE` one file per Belgian province and one for Brussels.
`level1_clubs.py` also tells which file each club came from, which decides its region. It looks for each included file
by its name in the same folder on the Mac, rather than downloading it from GitHub, so the pages show the local copy
throughout. If an included file isn't there, the script stops with a message, rather than build a page that quietly
lacks that file's clubs.

## Countries and regions

`COUNTRIES` in `countries.py` holds everything that differs per country: its code, its name and adjective in Dutch, the
folder of its page, its regions and which of them had a review round (`reviewed`), whether its clubs can be Fotobond
members, and the height of its map. Apart from the
keys of `NOTES` and `DOUBTS`, the scripts contain no country names or codes. They only ask what a country has, so
adding one takes no change to them.

A region is one Level 1 file with a name and a color, and usually a page of its own.

- A region with a number, such as an afdeling, always has a page. In a Fotobond country, that page shows the Fotobond
  members and the other clubs in two colors. (There is no afdeling 13.)
- A region without a number, such as a Belgian province, has a page if it has a `folder`. All its pins have the color
  that the region has on its country's page.
- The notes about the clubs of a region without a number are with its country's, under the country's code, so they show
  on both pages.

To add a country:

1. Add an entry to `COUNTRIES`, with its regions in the order in which the legend should show them. A country without
   regions is fine too: its pins are all blue, and its table has no region column.
2. Give it a code, and its regions numbers if they have any, that no other country or region uses: they are the keys
   of the pages and of `NOTES`. A region without a number gets a `folder` if it should have a page. `countries.py` stops with a message if they are not unique.
   `build-all-pages.sh` takes the keys from there, so it needs no change.

Every script starts by printing a warning for a `clubs*.level1.json` file that is not in `countries.py`, and for a
region's file that its country's own file doesn't include. So a forgotten country or region doesn't go missing
without a word. A club in such a file, or in the country's own file, has no region: it gets the plain blue, and an
empty region column.

The text of `clubs.html` that lists the countries is put together from `countries.py`. All texts are Dutch, whatever
the country.

## The pages

The pages form a tree: `index.html` ("Fotoclubs per land", photo clubs per country) links to one page per country, and
a country's page links to the pages of its regions, if they have one. Now all regions do.
The folders follow the same tree, and every map page is called `index.html`, so an address can end at its folder:
`.../review/nederland/` or `.../review/nederland/afd06/`.

- A page links to the pages above it ("← Alle landen › Nederland" at the top) and to the pages directly below it, but
  never to a page at its own level: from one region to another, the reader goes via the country's page.
- `clubs.html` is at the level of the country pages, so only `index.html` links to it.

A page can have notes and doubts about some of its clubs. They are kept in two lists in `review-page.py`, `NOTES` and
`DOUBTS`. Both are grouped first by the afdeling number (or by country code, for a club without one), then by the
club's `nickName`.

- `NOTES` fills the "Opmerking" (note) column, which every map page hides until the reader ticks "Toon de Opmerkingen
  kolom" below the table: why a name or town was chosen, for instance. These notes are not in the JSON and not shown
  in the apps.
- `DOUBTS` lists clubs whose afdeling is uncertain. They get a grey marker, and the question goes into the "Opmerking"
  column. The list is empty when nothing is in doubt.
- When a club moves to another afdeling or gets another `nickName`, move or rename its entries too, or they quietly
  disappear from the page. `review-page.py` prints a warning for every entry whose club is not there.

The map markers use colors from the Okabe-Ito palette, which people with color blindness can tell apart: green for a
Fotobond club, orange for another club, grey for a club whose afdeling is in doubt. On the Belgian page each region
has its own color, listed in the legend from west to east: green West-Vlaanderen, sky blue Oost-Vlaanderen,
vermillion Brussel, reddish purple Vlaams-Brabant, blue Antwerpen, yellow Limburg. That order is the one in `countries.py`,
because it describes Belgium, not the clubs. Orange is not used there, since it means "not a Fotobond member" on the
Dutch pages; green is, because six colors are needed and the Belgian pages have no Fotobond legend.
A club that stopped, or may have, is a dotted ring instead (see "Inactive and rejected clubs").
The legend above the map shows only the kinds of marker that occur on that page. On a country's page, a region's label
in the legend is a link to that region's page. The other labels have no page to link to.

## A country's page

A country's page has three parts, with links to them at the top: the map, the table of regions ("Per afdeling" or "Per
regio") and the list of all its clubs. A country without regions has no table.

- The table has one row per region, linked to the region's page if it has one, with its number of active clubs.
  A row "Zonder afdeling" or "Zonder regio" (without one) appears only when there are such clubs, so that the rows
  add up to the total.
- For a Fotobond country, the table also shows how many clubs are Fotobond clubs, and above it is a bar chart with one
  bar per region. The notes below the table explain the numbers; they name the afdelingen in `reviewed`.
- The table has no column with the date of each region's page, because it would be out of date as soon as that page is
  rebuilt without the country's. The date is in the footer of every page.
- On the map and in the list, a club's color and its "Afdeling" or "Regio" column are its region's. On the Dutch page
  that also shows where the data puts a club in the wrong afdeling: its pin has a different color than its neighbours.
- Okabe-Ito has only 8 colors, so the 16 colors of the afdelingen are from a larger palette. Color alone isn't enough
  to tell them apart, especially with color blindness, so the afdeling's number is printed inside every pin and legend
  dot. The pop-ups say whether a club is a Fotobond member, since the colors don't.
- The "Opmerking" column takes each club's note from `NOTES` and `DOUBTS` under the club's own afdeling or country.
- There is no clustering: clubs less than 50 m apart are spread in a small ring, as on the other pages.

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
- The "Kaart bijgewerkt" column of `index.html` shows the date each country page's file was last changed on the Mac. Every page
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
  "Bijzonderheden" (particulars) column, which the apps show too): the remark describes the club itself.
- No page links to the addresses in `badWebsites`, the web addresses that a club list blocks on purpose: the scripts
  only read `website`.

## Publishing the whole set

To rebuild everything before uploading `~/Desktop/review/` to `fcdegender.nl/hub/review/`, first check that the JSON
folder matches GitHub `main` (see "Data source"). Then run, from this folder:

```bash
./build-all-pages.sh
```

It runs `review-page.py` for every page in `countries.py`, then `remarks-page.py` and `index-page.py`. It stops at the
first script that fails.

- `index-page.py` goes last: its "Kaart bijgewerkt" column shows when each country's page was written, and its counts
  come from the same data.
- Read the output for lines that start with "Warning:", for instance a `NOTES` entry whose club moved to another
  afdeling (the warning says where the club is now). Fix those before uploading.
- A page that you don't rebuild keeps its old file in the folder, with the old date in its footer.
  After a change to the shared page layout, rebuild all of them.
- Upload the folder as a whole; its layout and file names are the website's.
  A page whose path changed stays online at its old address until it is deleted from the website.

## Cautions

- Running `review-page.py` overwrites that page's file in `~/Desktop/review/`.
  Don't run it as a test for an afdeling whose page is finished, unless that page is meant to be replaced.
- To test without touching `~/Desktop/review/`, run a script with `HOME` set to a scratch folder that holds a copy of
  `Developer/Xcode projects/SwiftUI/Photo Club Hub/JSON/`, for example `HOME=<scratch> python3 review-page.py 06`.
  The script then writes to that folder's `Desktop/review/` instead.
- Where the JSON lists an afdeling's personal members (Fotobond members who belong to no club; now in 03 and 16), they
  appear as one pseudo-club, as in the apps. It has a Fotobond number, so the afdeling's count of Fotobond clubs can be
  one higher than the Fotobond's own list of clubs.
- Regenerate `index.html`, `clubs.html` and the country's page after any change to the data or to a page.
