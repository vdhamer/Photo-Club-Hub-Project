# Created by Claude Code (guided by Peter van den Hamer) on 30/11/2026.

"""The countries the review pages cover, with their regions, shared by the review-page scripts.

To add a country, add an entry to COUNTRIES. Apart from the keys of NOTES and DOUBTS, the scripts contain no country
names or codes: they only ask what a country has (regions, regions with their own page, Fotobond clubs), so they need
no change.

A country's clubs come from clubs<code>.level1.json and the files it includes, as in the apps. A region is one of those
files. A club that is in the country's own file, or in a file not listed here, has no region.
"""

import posixpath
import sys
from dataclasses import dataclass
from pathlib import Path

from level1_clubs import clubs_with_sources
from status import status

JSON_DIR = Path.home() / "Developer/Xcode projects/SwiftUI/Photo Club Hub/JSON"
SITE = Path.home() / "Desktop/review"  # mirrors fcdegender.nl/hub/review, so it can be uploaded as one tree


@dataclass(frozen=True)
class Region:
    file: str  # the Level 1 file with its clubs, without .level1.json
    name: str
    color: str  # of its pins on the country's page
    # An afdeling's number. It is also the key of the region's page and notes, and is printed in its pins on the
    # country's page. Numbers must be unique across all countries.
    number: str = ""
    folder: str = ""  # folder of its page, inside the country's, for a region without a number

    @property
    def key(self):
        """The key to pass to review-page.py for the region's page: its number, or else e.g. "BE-Antwerpen"."""
        return self.number or self.file.removeprefix("clubs")


@dataclass(frozen=True)
class Country:
    code: str
    name: str  # the name, the adjective and the region words are Dutch, because the readers are
    adjective: str  # in the form used before a plural, e.g. "Nederlandse clubs"
    folder: str  # folder of the country's page, and of its regions' folders
    regions: tuple = ()  # in the order of the legend and the index
    region_words: tuple = ("regio", "regio's")  # singular and plural
    # The folder of the page of a region with a number, inside the country's, with {} for the number.
    region_folder: str = ""
    has_fotobond: bool = False  # whether its clubs can be a member of the Fotobond
    # The numbers of the regions that had a full search and a review round with their contact. Fotobond clubs come from
    # the roster, so they are complete everywhere; other clubs are only as complete as the search was, so these regions
    # have more. Add a region here when its round is done.
    reviewed: tuple = ()
    map_height: int = 520  # in pixels, on the country's page; a country that is taller than wide needs more

    @property
    def page(self):
        return f"{self.folder}/index.html"

    @property
    def region_word(self):
        return self.region_words[0]

    @property
    def numbered_regions(self):
        return [r for r in self.regions if r.number]

    def page_of(self, region):
        """The path of the region's own page, or "" if it has none."""
        if region is None:
            return ""
        folder = self.region_folder.format(region.number) if region.number else region.folder
        return f"{self.folder}/{folder}/index.html" if folder else ""

    def key_of(self, region):
        """The key that a region's clubs have in NOTES and DOUBTS: its number, or else the country's code."""
        return region.number if region and region.number else self.code

    def clubs(self):
        """All clubs of the country, as (region, club) pairs. The region is None for a club that has none."""
        by_file = {f"{r.file}.level1.json": r for r in self.regions}
        return [(by_file.get(source), club) for source, club in clubs_with_sources(self.path)]

    @property
    def path(self):
        return JSON_DIR / f"clubs{self.code}.level1.json"


# In the order of the index.
COUNTRIES = (
    # All 16 afdelingen, named as the Fotobond writes them; there is no afdeling 13.
    # The colors are the first 16 of Sasha Trubetskoy's 20 distinct colors. Okabe-Ito has only 8, so color alone doesn't
    # identify the afdeling: its number is printed in every pin and legend dot, which also keeps the pins apart for
    # readers with color blindness.
    Country(
        code="NL", name="Nederland", adjective="Nederlandse", folder="nederland", has_fotobond=True, map_height=860,
        region_words=("afdeling", "afdelingen"), region_folder="afd{}",
        reviewed=("03", "06", "15", "16"),
        regions=(
            Region("clubsNL01", "Groningen", "#e6194b", "01"),
            Region("clubsNL02", "Friesland", "#3cb44b", "02"),
            Region("clubsNL03", "Drenthe-Vechtdal", "#ffe119", "03"),
            Region("clubsNL04", "Transijssel", "#4363d8", "04"),
            Region("clubsNL05", "Twente", "#f58231", "05"),
            Region("clubsNL06", "Gelderland Zuid", "#911eb4", "06"),
            Region("clubsNL07", "Utrecht-'t Gooi", "#46f0f0", "07"),
            Region("clubsNL08", "Noord-Holland Noord", "#f032e6", "08"),
            Region("clubsNL09", "Kennemerland", "#bcf60c", "09"),
            Region("clubsNL10", "Amsterdam", "#fabebe", "10"),
            Region("clubsNL11", "Zuid-Holland Noord", "#008080", "11"),
            Region("clubsNL12", "Zuid-Holland Zuid", "#e6beff", "12"),
            Region("clubsNL14", "Zeeland", "#9a6324", "14"),
            Region("clubsNL15", "Brabant West", "#fffac8", "15"),
            Region("clubsNL16", "Brabant Oost", "#800000", "16"),
            Region("clubsNL17", "Limburg", "#aaffc3", "17"),
        )),
    # The provinces, and Brussels (a region, not a province), from west to east, so the legend reads like the map.
    # That order describes Belgium, not the clubs, so it is fixed here; Vlaams-Brabant comes before Antwerpen because
    # its center lies slightly further west. The colors are from the Okabe-Ito palette, safe for color blindness. They
    # avoid orange, which means "not a Fotobond member" on the afdeling pages. Green is used for one region anyway: six
    # colors are needed, and the Belgian page has no Fotobond legend to confuse it with.
    Country(
        code="BE", name="België", adjective="Belgische", folder="belgie",
        regions=(
            Region("clubsBE-WestVlaanderen", "West-Vlaanderen", "#009E73", folder="west-vlaanderen"),
            Region("clubsBE-OostVlaanderen", "Oost-Vlaanderen", "#56B4E9", folder="oost-vlaanderen"),
            Region("clubsBE-Brussel", "Brussel", "#D55E00", folder="brussel"),
            Region("clubsBE-VlaamsBrabant", "Vlaams-Brabant", "#CC79A7", folder="vlaams-brabant"),
            Region("clubsBE-Antwerpen", "Antwerpen", "#0072B2", folder="antwerpen"),
            Region("clubsBE-Limburg", "Limburg", "#F0E442", folder="limburg"),
        )),
)

# The map pages: the key to pass to review-page.py, with the page's country, and its region if the page is a region's.
_pages = [(r.key, c, r) for c in COUNTRIES for r in c.regions if c.page_of(r)] + [(c.code, c, None) for c in COUNTRIES]
PAGES = {key: (country, region) for key, country, region in _pages}
if len(PAGES) != len(_pages):  # a page would overwrite another one, and notes would land on the wrong clubs
    sys.exit("countries.py: two pages have the same key; region numbers and country codes must be unique")


def link(from_page, to_page):
    """The address of `to_page` in a link on `from_page`, both as paths from the top of the site. It is relative, and
    keeps the index.html, so it also works on pages opened from ~/Desktop/review before they are uploaded."""
    return posixpath.relpath(to_page, posixpath.dirname(from_page))


def counts(clubs):
    """The number of Fotobond clubs among these clubs, and the number of clubs."""
    # The afdeling's personal members (nickName Persoonlijk<NN>) count as one pseudo-club, as in the apps.
    # Only active clubs count: the pages count the clubs shown in the apps, which hide inactive, possibly inactive and
    # rejected ones.
    active = [c for c in clubs if status(c) == "active"]
    return sum(1 for c in active if c.get("optional", {}).get("nlSpecific", {}).get("fotobondNumber")), len(active)


def join(items, word="en"):
    """A Dutch enumeration: "a", "a en b" or "a, b en c"."""
    items = list(items)
    return f" {word} ".join([", ".join(items[:-1]), items[-1]] if len(items) > 1 else items)


def warn_about_missing_clubs():
    """Warns about club lists that the table above, or a country's own file, leaves out. Their clubs would be missing
    from the pages, or have no region, without a word."""
    listed = {c.path.name for c in COUNTRIES} | {f"{r.file}.level1.json" for c in COUNTRIES for r in c.regions}
    for path in sorted(JSON_DIR.glob("clubs*.level1.json")):
        if path.name not in listed:
            print(f"Warning: {path.name} is not in countries.py, so its clubs are missing or have no region",
                  file=sys.stderr)
    for country in COUNTRIES:
        reached = {region for region, _ in country.clubs()}
        for region in country.regions:
            if region not in reached and clubs_with_sources(JSON_DIR / f"{region.file}.level1.json"):
                print(f"Warning: {country.path.name} doesn't include {region.file}.level1.json, so its clubs are "
                      f"missing", file=sys.stderr)
