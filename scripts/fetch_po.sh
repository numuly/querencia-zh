#!/bin/bash
set -u
ROOT="${QUERENCIA_ZH_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
REPOS="querencia-shell querencia-editor querencia-einstellungen querencia-terminal querencia-archiv querencia-benachrichtigungen querencia-bilder querencia-dateisuche querencia-dokumente querencia-rechner querencia-screenshot querencia-sitzung querencia-software querencia-systemmonitor querencia-schnatter querencia-anmeldung"
TOKEN=$(gh auth token)
for r in $REPOS; do
  gh api "repos/querencia-desktop/$r/git/trees/main?recursive=1" -q '.tree[].path' 2>/dev/null \
    | grep -E '(^|/)po/(LINGUAS|[^/]+\.pot|[^/]+\.po)$' \
    | while read -r p; do echo "$r $p"; done
done | xargs -P 8 -n 2 bash -c '
  r="$0"; p="$1"; d="$ROOT/po/$r/$(dirname "$p")"; mkdir -p "$d";
  curl -sL --max-time 60 -H "Authorization: Bearer '"$TOKEN"'" -H "Accept: application/vnd.github.raw" \
    "https://api.github.com/repos/querencia-desktop/$r/contents/$p" -o "$d/$(basename "$p")"
'
