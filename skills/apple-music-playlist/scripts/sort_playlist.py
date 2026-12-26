#!/usr/bin/env python3
"""Copy a playlist into a new one, ordered by release date (macOS Music app).

The source playlist is only read. If the target already holds the first part
of the expected order, the script continues from there; if it holds anything
else, the script stops.
"""
import argparse
import json
import subprocess
import sys
from collections import Counter, defaultdict

FIELD, RECORD = "\x1f", "\x1e"

DUMP = '''
on run argv
with timeout of 600 seconds
tell application "Music"
set n to count of (every user playlist whose name is (item 1 of argv))
if n is not 1 then error "Expected exactly one playlist with this name, found " & n
set p to first user playlist whose name is (item 1 of argv)
if (count of tracks of p) is 0 then return ""
set ids to persistent ID of every track of p
set nms to name of every track of p
set als to album of every track of p
set dts to release date of every track of p
set yrs to year of every track of p
set tns to track number of every track of p
set dns to disc number of every track of p
end tell
set out to {}
set fs to character id 31
repeat with i from 1 to count of ids
set d to item i of dts
try
set ds to ((year of d) as text) & "-" & text -2 thru -1 of ("0" & ((month of d) as integer)) & "-" & text -2 thru -1 of ("0" & (day of d))
on error
set ds to ((item i of yrs) as text) & "-00-00"
end try
set end of out to (item i of ids) & fs & ds & fs & (item i of dns) & fs & (item i of tns) & fs & (item i of als) & fs & (item i of nms)
end repeat
set AppleScript's text item delimiters to (character id 30)
return out as text
end timeout
end run
'''

COUNT = '''
on run argv
tell application "Music" to return count of (every user playlist whose name is (item 1 of argv))
end run
'''

CREATE = '''
on run argv
tell application "Music" to make new user playlist with properties {name:(item 1 of argv)}
return "ok"
end run
'''

# argv: source, target, then the persistent IDs to append
APPEND = '''
on run argv
with timeout of 600 seconds
tell application "Music"
set src to first user playlist whose name is (item 1 of argv)
set dst to first user playlist whose name is (item 2 of argv)
repeat with i from 3 to count of argv
set x to item i of argv
duplicate (first track of src whose persistent ID is x) to dst
delay 0.4
end repeat
end tell
end timeout
return "ok"
end run
'''


def osa(script, *args):
    r = subprocess.run(["osascript", "-", *args], input=script, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"AppleScript error: {r.stderr.strip()}")
    return r.stdout.rstrip("\n")


def dump(name):
    text = osa(DUMP, name)
    keys = ("id", "date", "disc", "track", "album", "name")
    return [dict(zip(keys, rec.split(FIELD))) for rec in text.split(RECORD)] if text else []


def order(tracks, dates, album_order, newest_first):
    albums = defaultdict(list)
    for t in tracks:
        albums[t["album"]].append(t)

    def date_of(album):
        for prefix, date in dates.items():
            if album.lower().startswith(prefix.lower()):
                return date
        # Tracks of one album can carry different dates; the most common one wins.
        return Counter(t["date"] for t in albums[album]).most_common(1)[0][0]

    def rank(album):
        hits = (i for i, prefix in enumerate(album_order) if album.lower().startswith(prefix.lower()))
        return next(hits, len(album_order))

    names = sorted(albums, key=lambda a: (rank(a), a.lower()))
    names.sort(key=date_of, reverse=newest_first)  # stable: keeps the order of same-day albums
    result = []
    for a in names:
        print(f"{date_of(a)}  {len(albums[a]):>3}  {a}")
        result += sorted(albums[a], key=lambda t: (int(t["disc"]), int(t["track"])))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", help="name of the playlist to read")
    p.add_argument("target", help="name of the sorted playlist to create or continue")
    p.add_argument("--newest-first", action="store_true")
    p.add_argument("--config", help='JSON: {"dates": {"album prefix": "YYYY-MM-DD"}, '
                                    '"album_order": ["album prefix", ...]}')
    p.add_argument("--dry-run", action="store_true", help="print the order and change nothing")
    o = p.parse_args()
    if o.source == o.target:
        p.error("source and target must be different playlists")

    config = {}
    if o.config:
        with open(o.config, encoding="utf-8") as f:
            config = json.load(f)
    want = [t["id"] for t in order(dump(o.source), config.get("dates", {}),
                                   config.get("album_order", []), o.newest_first)]
    print(f"\n{len(want)} tracks in {o.source!r}")
    if len(set(want)) != len(want):
        print(f"note: {len(want) - len(set(want))} duplicate entries in the source")
    if o.dry_run:
        return

    if osa(COUNT, o.target) == "0":
        osa(CREATE, o.target)
    done = len(have := [t["id"] for t in dump(o.target)])
    if have != want[:done]:
        sys.exit(f"{o.target!r} already holds tracks in another order. Nothing was changed. "
                 "Choose another name.")
    for i in range(done, len(want), 25):
        osa(APPEND, o.source, o.target, *want[i:i + 25])
        print(f"{min(i + 25, len(want))}/{len(want)}", flush=True)

    got = [t["id"] for t in dump(o.target)]
    if got != want:
        sys.exit(f"MISMATCH: expected {len(want)} tracks, found {len(got)}, or the order differs")
    print(f"OK: {len(got)} tracks, order verified")


if __name__ == "__main__":
    main()
