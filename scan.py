"""List every album folder under ROOT with what's needed to pick genres.

Usage: python scan.py ROOT [OUT.tsv]
Prints one block per album (artist, album, year, track count, current genres,
top track artists) and, if OUT is given, writes a map skeleton
(folder<TAB>current-genres) to fill in for apply.py.
"""
import collections
import os
import sys

from mediafile import MediaFile

root = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else None
rows = []
for d, _, fs in sorted(os.walk(root)):
    mp3s = sorted(f for f in fs if f.lower().endswith(".mp3"))
    if not mp3s:
        continue
    rel = os.path.relpath(d, root)
    artists, genres, years = collections.Counter(), collections.Counter(), set()
    aa = al = ""
    for f in mp3s:
        mf = MediaFile(os.path.join(d, f))
        aa = aa or mf.albumartist or mf.artist or ""
        al = al or mf.album or ""
        artists[mf.artist or "?"] += 1
        genres["; ".join(mf.genres or [])] += 1
        if mf.year:
            years.add(mf.year)
    g = " | ".join(f"{k or '(blank)'} x{v}" for k, v in genres.items())
    top = ", ".join(a for a, _ in artists.most_common(8))
    print(f"## {rel}\n   {aa} - {al} {sorted(years)} [{len(mp3s)} tracks]\n   genres: {g}")
    if len(artists) > 1:
        print(f"   track artists: {top}")
    rows.append((rel, next(iter(genres)) if len(genres) == 1 else ""))
print(f"\n{len(rows)} albums")
if out:
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("# folder<TAB>genres  (e.g. 'Country; Pop', or SKIP to leave blank)\n")
        for rel, g in rows:
            fh.write(f"{rel}\t{g}\n")
    print(f"map skeleton written to {out}")
