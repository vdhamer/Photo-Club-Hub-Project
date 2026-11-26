# Created by Claude Code (guided by Peter van den Hamer) on 05/11/2026.

"""Returns the status of a club (or museum) in a Level 1 JSON file, by the rule of Data#116, shared by the review-page
scripts.

In `optional.logbook`, the last log entry that has a `status` decides: `active`, `inactive`, `possiblyInactive` or
`rejected`. Without such a log entry the organization is `active`. A log entry's `date` plays no part in the decision.
This is the rule the apps follow (`OrganizationStatus` in the Data package), so the pages show what the apps show.

A `status` that isn't one of those four strings, or one of the booleans it replaced (`isFormerClub`,
`isFormerMuseum`), is a mistake in the file. It is reported on stderr and has no effect, as in a release build of the
apps.

The review pages these scripts build show the deciding log entry's `date`, but not its `text` or `author`: Data#91
meant the logbook for maintainers (editing software, the HTML app's investigation view),
and its entries, somewhat technical working notes (in English).
To tell the reader of a review page in Dutch why we doubt a club still exists, add a sentence to that club's NOTES
entry in review-page.py, which fills the page's Opmerking column. That is not the club's remark, which describes the
club itself.
"""

import sys

STATUSES = ("active", "inactive", "possiblyInactive", "rejected")

_reported = set()  # the scripts ask for a club's status more than once, but each mistake is worth one warning


def _warn(message):
    if message not in _reported:
        _reported.add(message)
        print(f"Warning: {message}", file=sys.stderr)


def status_entry(organization):
    """The log entry that decides the organization's status, or None if no log entry has a valid `status`."""
    name = organization["idPlus"]["fullName"]
    result = None
    for entry in organization.get("optional", {}).get("logbook", []):
        for old_key in ("isFormerClub", "isFormerMuseum"):
            if old_key in entry:
                _warn(f"{name} has a log entry with {old_key}, replaced by \"status\" (Data#116)")
        if "status" not in entry:  # a log entry without a status has no opinion, so it leaves the result as it was
            continue
        if entry["status"] not in STATUSES:
            _warn(f"{name} has a log entry with an unknown status {entry['status']!r}, ignored")
            continue
        result = entry
    return result


def status(organization):
    """The organization's status: one of STATUSES, `active` if no log entry decides."""
    entry = status_entry(organization)
    return entry["status"] if entry else "active"
