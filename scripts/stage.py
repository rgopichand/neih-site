#!/usr/bin/env python3
"""Hidden test site at /.test/ -> live site at the repository root.

Test pages carry a noindex tag and a preview banner between TEST-ONLY markers;
promote strips them. Images live only at the root and are linked as /name.png.

  python3 scripts/stage.py check                      every .test page is hidden
  python3 scripts/stage.py new PAGE.html              start a test page
  python3 scripts/stage.py refresh PAGE.html [--force] copy a live page into .test
  python3 scripts/stage.py promote [PAGE.html ...]    publish (all pages if none named)
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEST = ROOT / ".test"
START, END = "<!-- TEST-ONLY:START -->", "<!-- TEST-ONLY:END -->"
NOINDEX = '<meta name="robots" content="noindex, nofollow">'
BLOCK = re.compile(re.escape(START) + ".*?" + re.escape(END) + r"\n?", re.S)
BANNER = ('<div id="test-banner" role="note" style="background:#8b5a1f;color:#fff;font:600 .85rem/1.4 system-ui,sans-serif;'
          'padding:8px 16px;text-align:center">TEST PREVIEW · not published · hidden from search engines. '
          '<a href="/{live}" style="color:#fff;text-decoration:underline">View the live page</a></div>')


def mark(html, name):
    if START in html:
        return html
    live = "" if name == "index.html" else name
    html, a = re.subn(r"(<meta name=\"viewport\"[^>]*>\n)", rf"\1{START}\n{NOINDEX}\n{END}\n", html, count=1)
    html, b = re.subn(r"(<body[^>]*>\n)", lambda m: f"{m.group(1)}{START}\n{BANNER.format(live=live)}\n{END}\n", html, count=1)
    if not (a and b):
        sys.exit(f"{name}: needs a viewport <meta> and a <body> tag, each on its own line")
    return html


def main(cmd, *args):
    force = "--force" in args
    names = [a for a in args if a != "--force"]
    if cmd == "check":
        bad = [p.name for p in TEST.glob("*.html") if NOINDEX not in p.read_text()]
        if bad:
            sys.exit("Not hidden: " + ", ".join(bad) + "  (fix: start pages with `stage.py new` or `refresh`)")
        print("OK: all test pages hidden")
    elif cmd == "new":
        dest = TEST / names[0]
        if dest.exists():
            sys.exit(f"{dest.name} already exists")
        title = dest.stem.replace("-", " ").title()
        dest.write_text(mark(
            '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{title} | NEIH</title>\n<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n'
            f"</head>\n<body>\n<main><h1>{title}</h1></main>\n</body>\n</html>\n", dest.name))
        print(f"created .test/{dest.name}")
    elif cmd == "refresh":
        for n in names:
            dest = TEST / n
            if dest.exists() and not force:
                sys.exit(f".test/{n} exists; --force discards its unpublished changes")
            html = re.sub(r'(href|src)="(?![a-z]+:|/|#)([^"]+\.(?:svg|png|jpe?g|webp|ico))"', r'\1="/\2"', (ROOT / n).read_text())
            dest.write_text(mark(html, n))
            print(f"copied {n} -> .test/{n}")
    elif cmd == "promote":
        pages = [TEST / n for n in names] or sorted(TEST.glob("*.html"))
        for p in pages:
            html = BLOCK.sub("", p.read_text())
            if NOINDEX in html or START in html or END in html:
                sys.exit(f"{p.name}: unbalanced TEST-ONLY markers; nothing more promoted")
            (ROOT / p.name).write_text(html)
            print(f"promoted {p.name}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["help"]))
