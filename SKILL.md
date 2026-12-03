---
name: plex-genres
description: Tag MP3 albums with Plex genres per the user's rules (whitelist, max 2, one genre set per album). Use when the user asks to add, fix, or check genres on music files or a music folder, or mentions lastgenre/beets genres for Plex.
---

# Plex genres

Replaces beets `lastgenre` (Last.fm now rejects beets' shared API key with "Pro Required").
You pick the genres; the scripts enforce the rules and do the writing.

All files live in this skill's folder (`SKILL_DIR` below):
- `genre-rules.yaml`: the rules. User-editable; it is the source of truth.
- `scan.py`, `apply.py`: helper scripts.
- `local.yaml` (optional, not committed): `default_root:` holds the music folder to use when the user doesn't name one.
  If it's missing and no folder was given, ask for one.

Python: use the beets pipx venv, which already has `mediafile` and `yaml`. Always run it with `-I`.
- Windows: `~/AppData/Local/pipx/pipx/venvs/beets/Scripts/python.exe`
- Linux/macOS: `~/.local/share/pipx/venvs/beets/bin/python`
- If neither exists: `pipx install beets`, or use any Python with `pip install mediafile pyyaml`.

## Steps

1. Read `genre-rules.yaml` in full; it may have changed since last time.
2. Scan: `python -I SKILL_DIR/scan.py ROOT <tmp>/map.tsv` → album list + map skeleton.
3. Fill in `map.tsv`: one line per album folder, `folder<TAB>Genre[; Genre]` or `SKIP`.
   - Follow the `guidance` section. One genre set per album, applied to every track.
   - Prefer `preferred_combos`; most specific genre first.
   - Unknown artist? Do a quick web search. Still unsure → `SKIP` and report it. Never guess silently.
   - Already-correct albums: keep their current value.
4. Dry run: `python -I SKILL_DIR/apply.py ROOT map.tsv`. Fix every ERROR; review the NOTE lines.
5. Write: add `--apply`. It backs up the old genres to `SKILL_DIR/backups/`, writes them, then checks every track.
   The user asked for this tagging, so no further confirmation is needed,
   unless the album already had genres and you would replace them. In that case, show the changes first.
6. Copy the final map into `SKILL_DIR/backups/` next to the backup.

## Report

- Count of albums/tracks tagged and the verify result (must be 0 mismatches).
- Albums left blank, low-confidence picks, judgement calls, non-preferred combos.
- Backup path and the undo command: `python -I SKILL_DIR/apply.py ROOT --restore <backup.json>`.

## Don'ts

- Don't use a genre that isn't in `allowed`, and never more than `max_genres`.
- Don't tag single tracks differently within one album.
- Don't run beets `lastgenre` with `force: yes`. With Last.fm blocked, it overwrites genres with blanks.
- Don't edit the rules file unless the user asks. When they give a new rule, offer to add it there.
- Don't commit `local.yaml`, `backups/` or map files. They hold machine-specific paths.
