# Notes for Claude

- Static HTML site, no build. Live = root, hidden test site = `.test/`. Edit `.test/` only; publish with `scripts/stage.py promote` only when the user approves.
- New test pages: `python3 scripts/stage.py new X.html`. Run `python3 scripts/stage.py check` before committing.
- Images stay at the root, linked as `/name.ext`. Don't copy them into `.test/`.
- Don't read `backup-12122026/`, `building-vision/` or `utilities/` (old copies / unrelated); read only the page you are changing, and only the part you need.
- Keep replies and diffs short.
