# plex-genres

A [Claude Code](https://claude.com/claude-code) skill that tags MP3 albums with
genres for Plex. It applies a small genre whitelist, at most 2 genres, and one
genre set per album, so every track on an album gets the same value.

It replaces beets' `lastgenre` plugin, which no longer works: Last.fm now
rejects the shared beets API key with "Pro Required".

Claude picks the genres. The scripts check them against your rules, back up the
old tags, write the new ones (ID3v2.4 multi-value, the same way beets does) and
verify every track.

## Install

```sh
git clone https://github.com/DubbleD83/plex-genres ~/.claude/skills/plex-genres
pipx install beets   # provides Python with mediafile + pyyaml
```

Optional: create `~/.claude/skills/plex-genres/local.yaml` with your default
music folder (it's ignored by git):

```yaml
default_root: '/path/to/music/staging'
```

## Use

In Claude Code: "tag the genres in my staging folder", or `/plex-genres`.

## Customize

Edit `genre-rules.yaml`. It holds the allowed genres, `max_genres`, the
preferred two-genre combos, artist overrides, album-title rules
(Holiday/Soundtrack), banned genres per artist, and plain-English guidance
for choosing genres.

## Scripts (usable on their own)

```sh
python scan.py ROOT [map.tsv]          # list albums, write a map skeleton
python apply.py ROOT map.tsv           # dry run: validate against the rules
python apply.py ROOT map.tsv --apply   # back up, write, verify
python apply.py ROOT --restore backups/genres-YYYYMMDD-HHMMSS.json
```

`map.tsv` has one line per album folder, relative to ROOT:
`folder<TAB>Genre[; Genre]`, or `SKIP` to leave the album blank.
