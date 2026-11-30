#!/bin/bash
# Created by Claude Code (guided by Peter van den Hamer) on 30/11/2026.

# Rebuilds every review page in ~/Desktop/review/, ready for uploading (see README.md, "Publishing the whole set").
# The pages come from PAGES in countries.py, so a new afdeling or country needs no change here.

set -euo pipefail # stop at the first script that fails, rather than go on with a half-built set

if [[ $# -ne 0 ]]; then
    echo "Usage: ./build-all-pages.sh (takes no arguments)" >&2
    exit 2
fi

cd "$(dirname "$0")"

keys="$(python3 -c 'from countries import PAGES; print(*PAGES)')"
for key in ${keys}; do # unquoted on purpose: one key per word
    python3 review-page.py "${key}"
done
python3 remarks-page.py
python3 index-page.py # last, because it shows when each country's page was written
