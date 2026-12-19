# neih-site

Static site for https://neih.technology/, served by GitHub Pages from `main`.

* **Live** = repository root. **Test** (hidden) = `.test/`, so `/X.html` is tested at `/.test/X.html`.
* Keep `.nojekyll`: without it Pages skips the `.test` folder.
* Test pages have a `noindex` tag and a TEST PREVIEW banner (between `TEST-ONLY` markers). Not password-protected.
* Images live only at the root; pages link them as `/name.png`, so test and live share them.
* Form messages from test pages get `[TEST]` in the subject.

**Workflow:** edit in `.test/` (new page: `python3 scripts/stage.py new page.html`) → review at `/.test/...` once on `main` →
publish via GitHub → Actions → *Test site* → *Run workflow* (or `python3 scripts/stage.py promote [page.html]` and commit).
