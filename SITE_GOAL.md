# Companion-site goal: an inspectable, fully reproducible preprint

Set by the author on 13 December 2026 as a durable goal separate from the
scientific goal in GOAL.md. It runs in parallel with finishing the paper and
never edits the manuscript, the theory or `moose_app/` behaviour. When this
goal needs a change in those scopes, record it under "Requests to the paper"
below.

## Objective

Publish the manuscript as an HTML preprint on GitHub Pages with Tufte-style
margin notes:

1. Every numbered equation that has a C++ implementation in `moose_app/`
   carries a margin note. Clicking it slides the margin left into a wide
   inspector that shows the implementing source with C++ highlighting,
   scrolled to the principal line, with the whole file scrollable and a file
   picker for the rest of the application.
2. Every figure and table produced by a verified example carries a margin note
   that opens that example's reproduction page in the same inspector.
3. Every example has its own page listing the complete recipe: MOOSE inputs,
   input generators, post-processing and plotting scripts, commands, cost and
   expected outputs, with every file viewable.
4. Every figure is 100% reproducible from a clean clone with `moose_app/` as
   committed.
5. Hovering an equation reference for one second shows that equation in a
   popup; clicking still jumps to it (added 13 December 2026).
   Citations and section references get the same popup: the bibliography
   entry with a clickable DOI, or the section title and first paragraph
   (added 13 December 2026).
6. Every equation with a symbolic (SymPy) derivation check carries a
   **SymPy** margin note that opens the check at its line, with the identity
   it proves and the command that runs it (added 13 December 2026).
7. On wide screens, body paragraphs break lines and hyphenate exactly as the
   PDF does (requested 13 December 2026).
8. The tooling is shared: the tools live in the workflow core
   (`.agent/shared/tools/preprint_site/`, skill `preprint-companion-site`),
   and everything specific to this paper lives in `site/site.json` and
   `site/data/`.

## How the site is built

| Step | Where | Command |
| --- | --- | --- |
| PDF (provides equation numbers and bibliography) | local | `latexmk -lualatex -outdir=build main.tex` |
| Manuscript HTML and figures (needs TeX, tex4ht, pdftocairo) | local, output committed in `site/manuscript/` | `python3 .agent/shared/tools/preprint_site/render_manuscript.py` |
| Site assembly (standard-library Python) | CI and local | `python3 .agent/shared/tools/preprint_site/build_site.py [--output DIR]` |
| Deployment | GitHub Actions `pages.yml`, shared `research-site.yml` | push to `main` |

Data: `site/site.json` holds the per-repository settings;
`site/data/equation-anchors.json` binds equation labels to source lines;
`site/data/derivation-checks.json` binds them to symbolic checks;
`examples/<id>/example.json` and `examples/<id>/README.md` describe each
example. The builder drops any anchor whose file no longer exists;
re-check anchors after editing an implementation.

## Acceptance criteria

- [x] Manuscript renders with the PDF's equation numbers, references and figures.
- [x] Margin code notes for every implemented equation (59 of 83 at creation;
      23 are theory or derivation steps).
- [x] One reproduction page per example; every listed file viewable.
- [x] Equation-reference hover popups (1 s delay; keyboard focus too).
- [x] Citation and section-reference hover popups (shared core v0.8.0):
      bibliography entry with DOI opening in a new tab; section title and first paragraph.
- [x] SymPy margin notes: 15 equations from `reduction/proof.py` and
      `reduction/verify_two_fluid_power.py` at creation.
- [x] No display wider than the text column (checked 13 December 2026).
- [x] PDF line breaks (shared core v0.7.0, 13 December 2026): 183 of 211
      body paragraphs (830 lines), the abstract, all 4 list items and all
      9 captions set line for line from a capture identical to the published
      PDF; formulas broken across lines are split where TeX broke them. Only
      headings, the title block, tables and bibliography entries reflow.
- [x] Live preview for writing and review (`watch.py`, shared core v0.7.0):
      follows the PDF build, rebuilds per unit of work, and Ask queues
      questions with their TeX source lines (Claude Code hook installed
      locally in `.claude/settings.json`).
- [ ] Derivation-check mappings marked `confidence: medium` reviewed by the author.
- [x] Generic tools moved to the shared workflow core
      (`.agent/shared/tools/preprint_site/`, release v0.5.0, 13 December 2026);
      this repository keeps only `site/site.json`, `site/data/` and the render.
- [ ] Every published figure regenerated with the committed `moose_app/`
      (see the status table).
- [ ] Every required input tracked: no recipe depends on `.agent-runtime/`
      or `build/` content that is not copied into `examples/`.
- [ ] Line anchors re-verified after each implementation change
      (`confidence: low` anchors reviewed by the author).
- [ ] KGD and gas–water figures added when their runs finish.
- [ ] Deployed site checked: links, inspector on desktop and narrow screens.

## Status of each example (13 December 2026)

| Example | Figures and tables | Code used for the published result | To reach full reproducibility |
| --- | --- | --- | --- |
| constitutive-reduction | `tab:reduction` | pure Python | Two table entries differ from the evidence in the last digit (5.16e-2 vs 5.17e-2; 1.46e-1 vs 1.47e-1). |
| matrix-flow | `tab:matrix-flow`, `fig:matrix-flow` | 7 Dec build (gone) and frozen cohort-r1 tree | Rerun on `moose_app/`; caption (d) mentions a smooth pulse absent from the current PDF. |
| resolved-slit-flow | `fig:slit-flow` | frozen cohort-r1 tree (48 source differences) | Rerun on `moose_app/`; update binary hash checks in the plot script. |
| subelement-slit-flow | `fig:slit-subelement`, `fig:slit-layers` | r6/r7 trees (inferred from timestamps) | Rerun on `moose_app/`; record the binary in the driver output. |
| capillary-band | `fig:capillary-band` | r10 = `moose_app/` | Track the `gas_water_fracture.py` template input and record its origin. |
| wl-consolidation | `tab:consolidation`, `fig:consolidation` | frozen cohort-r1 tree | Rerun on `moose_app/`; promote the refinement driver from `.agent-runtime/`. |
| kgd-propagation | pending | r4 and r9 trees (running) | Record generator arguments and command-line overrides; rerun or certify equivalence with `moose_app/`. |
| gas-water-fracture | pending | r10 = `moose_app/` (running) | Record command-line overrides (`end_time`, `dt_cap`) in the inputs. |

## Requests to the paper

- `moose_app/EQUATION_MAP.md`: `ADFracturePressureJumpFace` and
  `ADFracturePressureExteriorWork` belong with `eq:brinkman` and
  `eq:app-tractions`, not `eq:eg-flux`; the r10 build note is stale; eleven
  implemented labels are missing; several compiled objects are unlisted.
- C++ comments still cite retired labels (`eq:ct-*`, `eq:active-exterior-*`).
- `flow_drag_exponent` defaults to 0 (legacy weights); the paper's n = 8 holds
  only when the input sets it.
