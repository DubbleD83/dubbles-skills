# dubbles-skills

My [Claude Code](https://claude.com/claude-code) skills. Each folder under `skills/` is one skill.

| Skill | What it does |
|---|---|
| [plex-genres](skills/plex-genres/) | Tags MP3 albums with Plex genres from an editable whitelist (max 2, one set per album). Replaces beets `lastgenre`, which Last.fm now blocks. |

## Install

Clone the repo, then link each skill folder from `skills/` into `~/.claude/skills/`. Your edits stay
in the repo, so you can commit them and `git pull` on other machines.

**Windows (PowerShell, no admin needed):**
```powershell
git clone https://github.com/DubbleD83/dubbles-skills "$HOME\dubbles-skills"
New-Item -ItemType Junction -Path "$HOME\.claude\skills\plex-genres" -Target "$HOME\dubbles-skills\skills\plex-genres"
```

**Linux / macOS:**
```sh
git clone https://github.com/DubbleD83/dubbles-skills ~/dubbles-skills
mkdir -p ~/.claude/skills
ln -s ~/dubbles-skills/skills/plex-genres ~/.claude/skills/plex-genres
```

## plex-genres

Needs a Python with `mediafile` and `pyyaml`. `pipx install beets` provides one.

Optional: `skills/plex-genres/local.yaml` sets your default music folder (ignored by git):
```yaml
default_root: '/path/to/music/staging'
```

**Use:** in Claude Code, say "tag the genres in my staging folder" or run `/plex-genres`.

**Customize:** edit `skills/plex-genres/genre-rules.yaml`. It holds the allowed genres,
`max_genres`, preferred two-genre combos, artist overrides, album-title rules
(Holiday/Soundtrack), banned genres per artist, and plain-English guidance.

**Scripts** (also usable on their own):
```sh
python scan.py ROOT [map.tsv]          # list albums, write a map skeleton
python apply.py ROOT map.tsv           # dry run: validate against the rules
python apply.py ROOT map.tsv --apply   # back up, write, verify
python apply.py ROOT --restore backups/genres-YYYYMMDD-HHMMSS.json
```
`map.tsv` has one line per album folder (relative to ROOT):
`folder<TAB>Genre[; Genre]`, or `SKIP` to leave the album blank.
