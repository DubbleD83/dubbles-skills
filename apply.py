"""Validate and write per-album genres from a map file, per genre-rules.yaml.

Usage:
  python apply.py ROOT MAP.tsv            # dry run: validate + show final genres
  python apply.py ROOT MAP.tsv --apply    # back up, write, verify
  python apply.py ROOT --restore BACKUP.json

MAP.tsv lines: folder<TAB>Genre[; Genre]   (or SKIP). '#' lines are comments.
Folder is relative to ROOT. Every album folder must appear exactly once.
Artist and keyword overrides from the rules file win over the map.
"""
import datetime
import json
import os
import re
import sys

import yaml
from mediafile import MediaFile

HERE = os.path.dirname(os.path.abspath(__file__))
rules = yaml.safe_load(open(os.path.join(HERE, "genre-rules.yaml"), encoding="utf-8"))
allowed = {g.lower(): g for g in rules["allowed"]}
combos = {c.lower() for c in rules.get("preferred_combos", [])}
art_ov = {k.lower(): v for k, v in (rules.get("artist_overrides") or {}).items()}
kw_ov = [(re.compile(o["pattern"], re.I), o["genre"]) for o in rules.get("keyword_overrides") or []]
never = {k.lower(): {g.lower() for g in v} for k, v in (rules.get("never") or {}).items()}


def tracks(folder):
    return [os.path.join(folder, f) for f in sorted(os.listdir(folder)) if f.lower().endswith(".mp3")]


args = sys.argv[1:]
root = args[0]

if "--restore" in args:
    data = json.load(open(args[args.index("--restore") + 1], encoding="utf-8"))
    for p, g in data.items():
        mf = MediaFile(p)
        mf.genres = g
        mf.save()
    print(f"restored {len(data)} files")
    sys.exit(0)

mapf, do_apply = args[1], "--apply" in args
m, errors = {}, []
for n, line in enumerate(open(mapf, encoding="utf-8-sig"), 1):
    if not line.strip() or line.lstrip().startswith("#"):
        continue
    k, _, v = line.rstrip("\n").partition("\t")
    if k in m:
        errors.append(f"line {n}: duplicate folder {k}")
    m[k] = v.strip()

folders = sorted({os.path.relpath(d, root) for d, _, fs in os.walk(root)
                  if any(f.lower().endswith(".mp3") for f in fs)})
errors += [f"not in map: {f}" for f in folders if f not in m]
errors += [f"no such album folder: {k}" for k in m if k not in folders]

final, flags = {}, []
for f in folders:
    if f not in m:
        continue
    mf = MediaFile(tracks(os.path.join(root, f))[0])
    artist, album = (mf.albumartist or mf.artist or ""), (mf.album or "")
    v, why = m[f], "map"
    if artist.lower() in art_ov:
        v, why = art_ov[artist.lower()], "artist override"
    else:
        for rx, g in kw_ov:
            if rx.search(album):
                v, why = g, "keyword override"
                break
    if v.upper() == "SKIP" or not v:
        final[f] = None
        flags.append(f"left blank: {f}")
        continue
    gl = [g.strip() for g in v.split(";") if g.strip()]
    if len(gl) > rules["max_genres"]:
        errors.append(f"{f}: more than {rules['max_genres']} genres: {v}")
    for g in gl:
        if g.lower() not in allowed:
            errors.append(f"{f}: '{g}' not in allowed list")
        if g.lower() in never.get(artist.lower(), set()):
            errors.append(f"{f}: '{g}' is banned for {artist}")
    gl = [allowed.get(g.lower(), g) for g in gl]
    if len(gl) == 2 and "; ".join(gl).lower() not in combos:
        flags.append(f"non-preferred combo: {f} -> {'; '.join(gl)}")
    if why != "map" and v != m[f]:
        flags.append(f"{why}: {f} -> {v} (map said {m[f] or 'blank'})")
    final[f] = gl

for x in flags:
    print("NOTE ", x)
if errors:
    for e in errors:
        print("ERROR", e)
    sys.exit("Fix the errors above; nothing was written.")

n_tracks = sum(len(tracks(os.path.join(root, f))) for f, g in final.items() if g)
print(f"{len(final)} albums OK, {n_tracks} tracks to tag")
if not do_apply:
    print("Dry run only. Re-run with --apply to write.")
    sys.exit(0)

backup = {}
for f in final:
    for p in tracks(os.path.join(root, f)):
        backup[p] = MediaFile(p).genres or []
os.makedirs(os.path.join(HERE, "backups"), exist_ok=True)
bpath = os.path.join(HERE, "backups", datetime.datetime.now().strftime("genres-%Y%m%d-%H%M%S.json"))
json.dump(backup, open(bpath, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(f"backup: {bpath}")

for f, gl in final.items():
    if gl is None:
        continue
    for p in tracks(os.path.join(root, f)):
        mf = MediaFile(p)
        mf.genres = gl  # ID3v2.4 multi-value TCON, same as beets
        mf.save()

bad = 0
for f, gl in final.items():
    if gl is None:
        continue
    got = {tuple(MediaFile(p).genres or []) for p in tracks(os.path.join(root, f))}
    if got != {tuple(gl)}:
        bad += 1
        print("MISMATCH", f, got)
print(f"wrote {n_tracks} tracks; verify mismatches: {bad}")
