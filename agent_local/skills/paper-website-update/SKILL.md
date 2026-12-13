---
name: paper-website-update
description: This paper's companion-website conventions (publication limits, MOOSE code anchors, example status, clean-worktree rendering while other sessions edit the manuscript). Use together with the shared preprint-companion-site skill for any request touching site/, examples/ or SITE_GOAL.md in this repository.
---

# Paper website update (this repository)

The tools, features, update routine and data formats are documented in the
shared **preprint-companion-site** skill; read it first. The tools run from
the repository root as `python3 .agent/shared/tools/preprint_site/<tool>.py`.
Fix tool bugs in the shared core (research-agent-workflows), release it, then
advance this repository's pin in `.agent/shared`, `pages.yml` and
`research-project.yml` together. This file holds only what is specific to
this paper. `SITE_GOAL.md` is the site's durable goal; read it before work.

## This paper's data

- `site/site.json`: MOOSE application in `moose_app/` (`.C`/`.h`, note label
  **C++**), `main.tex`, `defs.tex`, `all.bib`, `build/`; tex4ht cannot take
  `\usepackage{fontspec,microtype}`, so that line is dropped for HTML.
  `exact_line_breaks` is on: body paragraphs keep the PDF's line breaks.
  The clean worktree needs the figure PDFs, which live in ignored `build/`
  subfolders: copy only the files named by `\includegraphics` (`build/` here
  holds tens of GB of run output; never copy whole folders). If a figure in
  `build/` is newer than the last site publish, another session may have
  regenerated it from uncommitted work: publish the new `body.html` and
  `meta.json` only, keep the committed `fig/` and `main.pdf`, and say so.
  The renderer must report the capture "identical to the published PDF";
  when rendering in a clean worktree, build that worktree's PDF first so its
  `build/main.aux` and `build/main.pdf` match its sources.
- `site/data/equation-anchors.json`: anchors into `moose_app/`. Lines must
  match the committed code. Another session may hold uncommitted
  `moose_app/` edits that move anchors; do not record those moves until that
  code is committed.
- `site/data/derivation-checks.json`: SymPy checks in
  `validation/reference_model/reduction/`. `proof.py` writes its own JSON
  under `build/`; `verify_two_fluid_power.py` refuses to overwrite
  `validation/evidence/reference-model/one-solid-two-fluid-power-r1.json`.
  Scripts under `reviews/*/snapshot/` are frozen records, never checks.
- `examples/<id>/`: eight recipes. Most published figures came from frozen
  source trees, not the committed `moose_app/`; keep the status table in
  `SITE_GOAL.md` honest until each figure is rerun.

## Rendering while others edit the manuscript

Other sessions often have uncommitted edits in `sections/` or `moose_app/`.
Never publish them through the render. Render in a clean worktree:

```sh
git worktree add --detach <dir> HEAD
cp <the files being published> <dir>/...       # e.g. the sections you edited
mkdir -p <dir>/build && for d in build/*/; do ln -s "$PWD/$d" "<dir>/$d"; done
(cd <dir> && latexmk -lualatex -outdir=build -interaction=nonstopmode main.tex)
PREPRINT_SITE_ROOT=<dir> python3 .agent/shared/tools/preprint_site/render_manuscript.py
rsync -a --delete <dir>/site/manuscript/ site/manuscript/
git worktree remove --force <dir>
```

Stage only the files you meant to publish.

## Publication limits

- Never publish `references/pdfs/`, `references/sources/talha-*`,
  `provenance/talha-original.bundle`, unpublished Tirmizi drafts, or review
  snapshots of them; `.gitignore` excludes them.
- `legacy/talha` is GPL-3.0 collaborator code; never relicense it.
- Pushing to `main` deploys the site; it needs the author's authorization
  for that session.
