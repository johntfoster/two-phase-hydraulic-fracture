---
name: paper-website-update
description: Build, update or port a LaTeX paper's companion website - an HTML preprint with equation-reference hover popups and Tufte margin notes that open the implementing code (C++ or other), the symbolic (SymPy) derivation check, or a figure's reproduction recipe in a sliding inspector. Use after manuscript, implementation, derivation-check, figure or example changes; to add an example or derivation check; to refresh equation-to-code anchors; to deploy; or to set the same site up in another repository. Use for any request touching site/, examples/ or SITE_GOAL.md.
---

# Paper website update

The site is a durable goal of its own: read `SITE_GOAL.md` first. Site work
never edits `*.tex`, the bibliography or implementation behaviour. Record what
the paper side must change under "Requests to the paper" in `SITE_GOAL.md`.

## Features (keep all of them working)

- **Preprint.** The whole manuscript in HTML (tex4ht + MathJax 3), equation
  numbers identical to the PDF, justified text, title/authors/affiliations from
  `\title`/`\author`/`\affil`, bibliography with a doi.org link for every entry
  that has a `doi` field.
- **Equation popups.** Hovering an equation reference for 1 s (or focusing it
  with the keyboard) shows that equation in a popup; clicking still jumps to
  it. The popup copies the rendered display, so it always matches.
- **Margin notes**, stacked in one margin column per display:
  - code label (e.g. **C++**): opens the implementing source at the line that
    evaluates the equation, with tabs when several objects implement it;
  - **SymPy**: opens the symbolic derivation check at the line of each check,
    with the identity it proves and the command to run it;
  - **RUN**: on figures and tables, opens the example's reproduction page.
- **Inspector.** Clicking a note slides a panel in from the right and shifts
  the text left; the code viewer is highlighted and scrollable through the
  whole file. `?inspect=<label>[&kind=code|proof|repro][&noscroll=1]` is a
  shareable deep link that opens one note.
- **Reproduction pages** per example, listing every file it needs, plus a
  setup page; every listed file opens in the source viewer.

## Pieces

Generic tools (identical in every repository; do not add paper-specific text):

| Path | Role |
| --- | --- |
| `site/siteconfig.py` | reads `site/site.json` over defaults |
| `site/render_manuscript.py` | tex4ht → `site/manuscript/{body.html,meta.json,fig/,main.pdf}`; run locally, output committed |
| `site/refresh_anchors.py` | relocates code anchors by `anchor_text`; `--check` fails on drift |
| `site/build_site.py` | assembles the site (stdlib Python; CI runs it); fails on a missing derivation anchor or label |
| `site/static/` | `style.css`, `manuscript.js` (popups, notes, inspector), `viewer.js`, `example.js`, vendored MathJax 3.2.2 (tex-svg-full renamed tex-svg.js), highlight.js 11.10.0, marked 12.0.2 |
| `.github/workflows/pages.yml` | calls the shared `research-site.yml` with `build-argv: ["python3","site/build_site.py"]` |

Per-repository data (curated):

| Path | Contents |
| --- | --- |
| `site/site.json` | repository URL, brand, `main_tex`, `macros_tex`, `bib`, `build_dir`, preamble lines tex4ht cannot take (`html_drop_preamble_lines`), `equation_label_prefix`, `code` (name, note label, description, dirs, suffixes, exclude, extra files), `examples_dir`, examples page text, output dir |
| `site/data/equation-anchors.json` | `equations`: label → implementations `{file, line, line_end, object, method, role, confidence, anchor_text}` |
| `site/data/derivation-checks.json` | `scripts`: `{script, title, run, writes, summary, checks: [{name, anchor_text, labels, confidence, statement}]}` |
| `examples/<id>/example.json`, `README.md`, `inputs/` | one reproduction recipe per verified example |
| `examples/SETUP.md` | building the implementation |
| `SITE_GOAL.md` | the site's durable goal and honest per-example status |

## Routine update (after manuscript or code changes)

1. **PDF first.** Equation numbers and the bibliography come from the PDF
   build (shared latex-workshop-recompile skill).
2. **Render.** `python3 site/render_manuscript.py`. It must report 0 TeX
   errors and 0 unresolved references, and as many equation blocks as
   numbered displays. Figures are rasterized from the build PDFs named in
   `\includegraphics`. Add a verified DOI to the bibliography rather than
   editing HTML.
   - If another session has uncommitted manuscript edits, render in a clean
     worktree (`git worktree add --detach <dir> HEAD`, copy in only the files
     being published, symlink the figure directories under `build/`) and copy
     its `site/manuscript/` back, so unreviewed text is not published.
3. **Anchors.** `python3 site/refresh_anchors.py`. Shifted code is relocated
   automatically. For a **broken** anchor, open the equation and the code, fix
   `file`/`line`/`line_end`/`role`, and delete `anchor_text` to re-record it.
   For an **unmapped** label add an entry: the lines that evaluate the
   expression, not the declaration, or `"implementations": []` with a note.
   Remove **stale** labels. `--check` must pass.
4. **Derivation checks.** When a symbolic check is added or changed, add or
   edit its entry in `site/data/derivation-checks.json`. `anchor_text` must
   occur exactly once in the script (the build fails otherwise); `labels` are
   the equations whose derivation the check proves. State limits in the
   `statement` (e.g. a special case only) and use `confidence` `medium` when
   the mapping to the printed equation is indirect. Only scripts that check
   the current manuscript belong here; frozen review snapshots do not.
5. **Examples.** If a figure, table or driver changed, update its example. If
   a run finished, set `status` to `complete` and remove the gap from
   `SITE_GOAL.md`.
6. **Build and inspect.** `python3 site/build_site.py`; any
   `missing in <example>` line is a defect. Before committing, verify:
   - **Widths.** No display wider than the text column (714 px at the default
     width): load the page headless, compare each `.eqblock mjx-container svg`
     width with the `article` width, and split any overrun in the source,
     resolving its number with the latex-equation-resolver skill and keeping
     every bracket pair on one line.
   - **Popups and notes** with a probe script and screenshots.

   Headless snap Chromium cannot read hidden directories or write `/tmp`, so
   build into `$HOME/snap/chromium/common/<name>` with `--output`, and use
   `--allow-file-access-from-files --virtual-time-budget=20000`. Scrolled
   captures come out blank: use a tall window (e.g. 1500x9000) with
   `noscroll=1`. Chromium resizes the page at capture time, and a resize
   closes the popup, so a popup screenshot needs the popup's `hidden` setter
   disabled in the probe; check popup timing from `--dump-dom` instead.
7. **Commit and deploy** with the shared `commit` skill. A push to `main`
   deploys through `pages.yml`; pushing needs the author's authorization for
   that session. Then check the run conclusion (`gh run list --workflow
   pages.yml`) and fetch the deployed page and one example page.

## Adding or revising an example

1. Trace the chain: figure PDF → plot script → evidence it reads → inputs →
   input generator and its exact arguments → binary or source tree. Record
   gaps honestly; never claim reproducibility that has not been rerun.
2. `examples/<id>/example.json`: `order`, `labels` (manuscript `fig:`/`tab:`
   labels, which place the **RUN** notes), `status` (`complete`, `running`,
   `pending`), `cost`, and `files`, each `{path, role}`.
3. Copy needed files that live under ignored directories into
   `examples/<id>/inputs/<original path minus first directory>` (at most 5 MB
   each) and name the origin in `role`. Prefer drivers that write tracked inputs.
4. `README.md`: what is verified against what, commands from the repository
   root, outputs, cost, the code revision of the published result, known gaps.
5. Rebuild and open `reproduce/<id>.html`.

## Porting to another repository

1. Copy the generic tools listed above unchanged, including the vendored
   libraries, and `pages.yml`.
2. Write `site/site.json` for that paper. Check `html_drop_preamble_lines`
   by running the renderer: packages tex4ht rejects (fontspec, microtype,
   unicode-math) go there. The `\eqref` override is injected after
   `\input{<macros_tex>}`, or before `\begin{document}` when there is none.
3. Start `site/data/equation-anchors.json` as `{"equations": []}` and run
   `refresh_anchors.py` to list unmapped labels; map them as in step 3 above.
   Add `derivation-checks.json` and `examples/` as they exist; both are optional.
4. Render, build, run the width check, and inspect every feature listed at the
   top. The renderer handles `equation`, `align`, `gather`, `multline`,
   `flalign`, `eqnarray` and their starred forms. Extra labels in a
   multi-row display become anchors inside the same block.
5. Add a `SITE_GOAL.md` and install this skill in the new repository.

## Rules

- Never publish third-party PDFs, unpublished collaborator material or review
  snapshots of them. Here that means `references/pdfs/`,
  `references/sources/talha-*` and `provenance/talha-original.bundle`;
  `.gitignore` excludes them.
- Keep vendored libraries pinned and local; no CDN links.
- `site/manuscript/` is generated: re-render it, never hand-edit it.
- Low-confidence anchors stay marked until the author reviews them.
