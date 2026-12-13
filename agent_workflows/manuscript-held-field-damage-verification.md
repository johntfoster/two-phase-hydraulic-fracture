# Manuscript checkpoint for held-field damage verification

The canonical working paper is `build/main.pdf`,75 pages. The current binding
is `validation/evidence/reference-model/KGD-held-field-damage-verification-r2-manuscript.json`.
All275 direct bindings pass. The predecessor74-page manuscript and its
sources are preserved under
`.archive/KGD-held-field-paper-predecessor-20261210-r1/`; the current snapshot
is `.archive/KGD-held-field-paper-snapshot-20261210-r2/`.

The added text on page72 reports measured displacement-gradient norms and
the finite/limiting damage test-vector differences on three qualified saved
fields. It defines the derivative-control force scale, includes constraint
reaction nodes in the reported vector norm and distinguishes the joint
material path from isolated strain refinement. It explicitly supplies no
pressure-error bound or coupled-solution convergence claim. The existing
8.31% late pressure discrepancy remains unresolved.

Only the KGD verification source changed. No equations or figure artifacts
changed. All15 placements remain bound to their existing evidence; the first
13 figure pages are pixel-identical. Figure14 is now on page73 and Figure15
on page74, before the references on page75. LuaLaTeX/latexmk completed with
no overfull displays, undefined references or fatal errors. Rendered pages
71–75 were visually inspected.

The first binding attempt retained two flags describing the predecessor's
figure replacement. Its scientific values and PDF were unchanged, but it
was not promoted. The r2 manifest sets both figure-artifact-preservation
flags to true and the figure14-replacement flag to false. The separate
`KGD-held-field-manifest-metadata-correction-r1.json` preserves this correction
and the original records. No historical manifest was rewritten.

The current working paper remains pending full scientific acceptance.
Matched mesh/time checks, complete Wilson--Landis recovery and physical
opening/propagation gates remain outstanding. Use the actual owner/rank
observer `.agent-runtime/poll-goal-workers-r30.py`; its queued backtracking
control is an experiment with no demonstrated speedup or production promotion.
