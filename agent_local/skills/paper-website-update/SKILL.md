---
name: paper-website-update
description: Update this paper's companion website (HTML preprint with margin code inspection and per-example reproduction pages) after manuscript, implementation, figure or example changes; add or revise an example; refresh equation-to-code anchors; build, check and deploy the site. Use for any request touching site/, examples/ or SITE_GOAL.md.
---

# Paper website update

The site is a durable goal of its own: read `SITE_GOAL.md` first. It presents
the manuscript in HTML with Tufte margin notes. **C++** notes open the
implementing source at the principal line. **RUN** notes open a figure's
reproduction page. Site work never edits `*.tex`, `all.bib` or `moose_app/`
behaviour. Record what the paper side must change under "Requests to the
paper" in `SITE_GOAL.md`.

## Pieces

| Path | Role | Who writes it |
| --- | --- | --- |
| `site/render_manuscript.py` | tex4ht → `site/manuscript/{body.html,meta.json,fig/,main.pdf}` | run locally, output committed |
| `site/data/equation-anchors.json` | label → `{file, line, line_end, object, method, role, confidence, anchor_text}` | curated; kept current by `site/refresh_anchors.py` |
| `examples/<id>/example.json` | title, order, labels, status, cost, binary, files (each `{path, role}`) | curated |
| `examples/<id>/README.md` | reproduction instructions, rendered on the example page | curated |
| `examples/<id>/inputs/` | copies of generated inputs that otherwise live in ignored `.agent-runtime/` or `build/` | copied, ≤ 5 MB a file |
| `examples/SETUP.md` | building MOOSE and the app | curated |
| `site/build_site.py` | assembles `.agent-runtime/site` (stdlib Python; CI runs it) | — |
| `site/static/` | CSS, `manuscript.js` (margin and inspector), `viewer.js`, `example.js`, vendored MathJax, highlight.js, marked | — |
| `.github/workflows/pages.yml` | calls the shared `research-site.yml`, deploys on push to `main` | — |

## Routine update (after manuscript or code changes)

1. **PDF first.** Equation numbers and the bibliography come from the PDF build:
   `latexmk -lualatex -outdir=build main.tex` (shared latex-workshop-recompile skill).
2. **Render the manuscript.** Run `python3 site/render_manuscript.py`. It must
   report 0 TeX errors and 0 unresolved references. The number of equation
   blocks must equal the number of `\label{eq:` in the active sections. Figures
   are rasterized from the `build/` PDFs named in `\includegraphics`.
   The title, authors and affiliations come from `\title`, `\author` and
   `\affil` (authblk) in `main.tex`. Each bibliography entry gets a DOI link
   from the `doi` field of `all.bib`, so add a verified DOI there rather than
   editing the HTML. The renderer reports the count; it should equal the
   number of cited entries that have a DOI.
3. **Refresh anchors.** Run `python3 site/refresh_anchors.py`. Shifted code is
   relocated automatically. For each **broken** anchor, open the equation and
   the code, then fix `file`/`line`/`line_end`/`role`. Delete `anchor_text` so
   that the script re-records it. For each **unmapped** label, add an entry:
   - with an implementation, list the lines that evaluate the expression, not
     the declaration;
   - otherwise use `"implementations": []` with a note.

   For **stale** labels, remove the entry. `--check` must then pass.
4. **Examples.** If a figure, table or driver changed, update that example (see
   below). If a run finished, set `status` to `complete`, add its figure label
   and remove the gap from `SITE_GOAL.md`.
5. **Build and inspect locally.**
   `python3 site/build_site.py` writes `.agent-runtime/site`. Any
   `missing in <example>` line is a defect. For a visual check, headless snap
   Chromium cannot read hidden directories or write `/tmp`, so build into
   `$HOME/snap/chromium/common/fracsite` with `--output`. Then screenshot with
   `--allow-file-access-from-files --virtual-time-budget=15000`. Use a tall window and
   `?inspect=<label>&noscroll=1`, because scrolled headless captures come out
   blank. `?inspect=<label>` is also the shareable deep link that opens one note.
6. **Commit and deploy.** Commit with the shared `commit` skill. A push to `main`
   deploys through `pages.yml`. Pushing needs the author's authorization for
   that session. After the push, check the workflow conclusion
   (`gh run list --workflow pages.yml`). Fetch the deployed page and one example
   page.

## Adding or revising an example

1. Trace the full chain: figure PDF → plot script → evidence it reads → MOOSE
   inputs → input generator and its exact arguments → binary or source tree.
   Record the gaps honestly; never claim reproducibility that has not been rerun.
2. Create `examples/<id>/example.json`. Use `order` for the listing and
   `labels` with the manuscript `fig:`/`tab:` labels. These place the **RUN**
   margin notes; the renderer gives each label an element id. Set `status` to
   `complete`, `running` or `pending`. List every file the recipe needs in
   `files`, with a one-line `role`.
3. Copy any needed file that lives under `.agent-runtime/` or `build/` into
   `examples/<id>/inputs/<original path minus first directory>`. List the copy
   and name its origin in `role`. Prefer changing the driver so that it writes
   tracked inputs.
4. Write `README.md`: what is verified and against what, commands from the
   repository root through the conda wrapper, outputs, cost, the code revision
   used for the published result, and known gaps.
5. Rebuild and open `reproduce/<id>.html`.

## Rules

- Never publish files from `references/pdfs/`, `references/sources/talha-*`,
  `provenance/talha-original.bundle` or review snapshots of them. These are
  third-party or unpublished collaborator material; `.gitignore` excludes them.
- Keep vendored libraries pinned and local; do not switch to CDN links.
- `site/manuscript/` is generated: do not hand-edit it, re-render it.
- Low-confidence anchors stay marked in the JSON until the author reviews them.
