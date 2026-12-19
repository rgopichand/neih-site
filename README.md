# neih-site

Static site for https://neih.technology/, served by GitHub Pages from `main`.

## Live and test sites

| | Live | Test (hidden) |
|---|---|---|
| Home | https://neih.technology/ | https://neih.technology/.test/ |
| Vision | https://neih.technology/building-vision.html | https://neih.technology/.test/building-vision.html |
| Any page `X.html` | `/X.html` | `/.test/X.html` |

* The repository root is the **live** site; the `.test/` folder is the **test** site.
* `.nojekyll` must stay in the root: without it GitHub Pages skips folders that start with a dot, and `/.test/` returns 404.
* Every test page carries a `noindex` tag and a "TEST PREVIEW" banner between `<!-- TEST-ONLY:START -->` and `<!-- TEST-ONLY:END -->` markers. Search engines won't list it, but anyone with the link can open it, so keep nothing confidential there.
* Request Information messages sent from a test page arrive with `[TEST]` in the subject.

## Workflow

1. **Draft** in `.test/` only. For a new page: `python3 scripts/stage.py new my-page.html`.
   To restart a test page from the live one: `python3 scripts/stage.py refresh building-vision.html --force`.
2. **Review** at `https://neih.technology/.test/...` once the change is on `main`.
3. **Publish** when approved: GitHub → Actions → *Test site* → *Run workflow* (leave *pages* empty for everything, or name pages).
   Or locally: `python3 scripts/stage.py promote [page.html ...]`, then commit. Promotion removes the TEST-ONLY blocks.

`python3 scripts/stage.py check` (also run on every push touching `.test/`) fails if a test page isn't marked hidden.
