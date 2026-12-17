#!/bin/bash
# Session log and backups for the user's O4 annotation. Never reads the form's content:
# backups are byte copies (cp -p) plus their SHA256.
#
#   o4_session.sh start O4-07    # opens a session on a case
#   o4_session.sh end   O4-07    # closes it, appends to o4_sessions_log.csv, then backs up
#   o4_session.sh backup         # backup only
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
FORM="$HERE/../O4_ANNOTATION_FORM.csv"
LOG="$HERE/o4_sessions_log.csv"
OPEN="$HERE/.open_session"
BK="$HERE/backups"

backup() {
  mkdir -p "$BK"
  local ts dst
  ts="$(date +%Y%m%dT%H%M%S)"
  dst="$BK/O4_ANNOTATION_FORM_${ts}.csv"
  [ -e "$dst" ] && { echo "exists: $dst" >&2; exit 1; }
  cp -p "$FORM" "$dst"
  (cd "$BK" && shasum -a 256 "$(basename "$dst")") >> "$BK/SHA256SUMS_BACKUPS.txt"
  tail -1 "$BK/SHA256SUMS_BACKUPS.txt"
}

case "${1:-}" in
  start)
    [ -n "${2:-}" ] || { echo "usage: $0 start O4-NN" >&2; exit 2; }
    [ -e "$OPEN" ] && { echo "session already open: $(cat "$OPEN")" >&2; exit 1; }
    echo "$2 $(date +%s) $(date '+%Y-%m-%dT%H:%M:%S%z')" > "$OPEN"
    echo "started $2";;
  end)
    [ -e "$OPEN" ] || { echo "no open session" >&2; exit 1; }
    read -r cid t0 iso0 < "$OPEN"
    [ -z "${2:-}" ] || [ "$2" = "$cid" ] || { echo "open session is $cid, not $2" >&2; exit 1; }
    t1="$(date +%s)"
    echo "$cid,$iso0,$(date '+%Y-%m-%dT%H:%M:%S%z'),$(( (t1 - t0 + 30) / 60 ))" >> "$LOG"
    rm "$OPEN"
    tail -1 "$LOG"
    backup;;
  backup) backup;;
  *) echo "usage: $0 start O4-NN | end [O4-NN] | backup" >&2; exit 2;;
esac
