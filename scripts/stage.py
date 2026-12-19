#!/usr/bin/env python3
"""Staging helper for the hidden test site at https://neih.technology/.test/

The live site is the repository root. The test site is the .test/ folder, a
mirror of it where changes are drafted and reviewed before they go live.

Every page in .test/ carries two blocks fenced by TEST-ONLY markers:
  * in <head>: <meta name="robots" content="noindex, nofollow"> so search
    engines never list the test pages;
  * after <body>: a banner that says the page is a test preview.
Promotion strips those blocks, so the live copy is exactly the reviewed page
without the test furniture.

Commands (run from anywhere in the repository):
  python3 scripts/stage.py check                 every .test page is hidden
  python3 scripts/stage.py new PAGE.html         start a new test page
  python3 scripts/stage.py refresh [PAGE.html..] re-copy live page(s) into .test
                                                 (asks for --force to overwrite)
  python3 scripts/stage.py promote [PAGE.html..] publish test page(s) to live
                                                 (all pages and assets if none named)
"""
import argparse
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEST = ROOT / ".test"
DOMAIN = (ROOT / "CNAME").read_text().strip() if (ROOT / "CNAME").exists() else "neih.technology"

START, END = "<!-- TEST-ONLY:START -->", "<!-- TEST-ONLY:END -->"
BLOCK_RE = re.compile(r"[ \t]*" + re.escape(START) + r".*?" + re.escape(END) + r"[ \t]*\n?", re.S)
NOINDEX = '<meta name="robots" content="noindex, nofollow">'
# Assets the pages use; promoted along with the pages so image changes go live too.
ASSET_EXT = {".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".css", ".js", ".json", ".pdf", ".txt"}


def live_url(name):
    return f"https://{DOMAIN}/" + ("" if name == "index.html" else name)


def head_block():
    return f"{START}\n{NOINDEX}\n{END}\n"


def banner_block(name):
    return (
        f"{START}\n"
        '<div id="test-banner" role="note" style="background:#8b5a1f;color:#fff;font:600 .85rem/1.4 system-ui,sans-serif;'
        'padding:8px 16px;text-align:center">TEST PREVIEW · not published · hidden from search engines. '
        f'<a href="{live_url(name)}" style="color:#fff;text-decoration:underline">View the live page</a></div>\n'
        f"{END}\n"
    )


def add_markers(html, name):
    """Insert the test-only blocks into a page that has none."""
    if START in html:
        return html
    html, n1 = re.subn(r"(<meta name=\"viewport\"[^>]*>\n?)", lambda m: m.group(1) + head_block(), html, count=1)
    if not n1:
        html, n1 = re.subn(r"(<head[^>]*>\n?)", lambda m: m.group(1) + head_block(), html, count=1, flags=re.I)
    html, n2 = re.subn(r"(<body[^>]*>\n?)", lambda m: m.group(1) + banner_block(name), html, count=1, flags=re.I)
    if not (n1 and n2):
        sys.exit(f"{name}: could not find <head> and <body> to mark as a test page")
    return html


def strip_markers(html):
    return BLOCK_RE.sub("", html)


def test_pages(names):
    if names:
        pages = [TEST / n for n in names]
        missing = [p.name for p in pages if not p.exists()]
        if missing:
            sys.exit("Not in .test/: " + ", ".join(missing))
        return pages
    return sorted(TEST.glob("*.html"))


def cmd_check(_args):
    bad = [p.name for p in sorted(TEST.glob("*.html")) if NOINDEX not in p.read_text() or START not in p.read_text()]
    if bad:
        print("These .test pages are not marked as hidden test pages:", ", ".join(bad))
        print("Fix with:  python3 scripts/stage.py refresh --mark-only " + " ".join(bad))
        return 1
    print(f"OK: {len(list(TEST.glob('*.html')))} test page(s), all hidden from search engines.")
    return 0


def cmd_new(args):
    name = args.page if args.page.endswith(".html") else args.page + ".html"
    dest = TEST / name
    if dest.exists():
        sys.exit(f".test/{name} already exists")
    title = name[:-5].replace("-", " ").title()
    html = (
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{title} | NEIH</title>\n"
        '<link rel="icon" href="favicon.svg" type="image/svg+xml">\n</head>\n<body>\n'
        f"<main>\n  <h1>{title}</h1>\n</main>\n</body>\n</html>\n"
    )
    dest.write_text(add_markers(html, name))
    print(f"Created .test/{name}  ->  https://{DOMAIN}/.test/{name}")
    return 0


def cmd_refresh(args):
    names = args.pages or [p.name for p in sorted(ROOT.glob("*.html"))]
    for name in names:
        dest = TEST / name
        if args.mark_only:
            if not dest.exists():
                sys.exit(f".test/{name} does not exist")
            dest.write_text(add_markers(dest.read_text(), name))
            print(f"marked   .test/{name}")
            continue
        src = ROOT / name
        if not src.exists():
            sys.exit(f"{name} is not on the live site")
        new = add_markers(src.read_text(), name)
        if dest.exists() and dest.read_text() != new and not args.force:
            print(f"skipped  .test/{name} (it has unpublished changes; use --force to discard them)")
            continue
        dest.write_text(new)
        print(f"copied   {name} -> .test/{name}")
    return 0


def cmd_promote(args):
    pages = test_pages(args.pages)
    if not pages:
        sys.exit("Nothing to promote")
    for p in pages:
        html = strip_markers(p.read_text())
        if START in html or END in html or NOINDEX in html:
            sys.exit(f"{p.name}: unbalanced TEST-ONLY markers, nothing promoted")
        (ROOT / p.name).write_text(html)
        print(f"promoted .test/{p.name} -> {p.name}")
    if not args.pages:  # a full promotion also publishes images and other assets
        for a in sorted(TEST.iterdir()):
            if a.is_file() and a.suffix.lower() in ASSET_EXT:
                shutil.copy2(a, ROOT / a.name)
                print(f"asset    .test/{a.name} -> {a.name}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    n = sub.add_parser("new"); n.add_argument("page")
    r = sub.add_parser("refresh"); r.add_argument("pages", nargs="*")
    r.add_argument("--force", action="store_true"); r.add_argument("--mark-only", action="store_true")
    p = sub.add_parser("promote"); p.add_argument("pages", nargs="*")
    args = ap.parse_args()
    return {"check": cmd_check, "new": cmd_new, "refresh": cmd_refresh, "promote": cmd_promote}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
