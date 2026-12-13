> **Shared conservative EG formulation (4 November 2026):** all six active
> examples use phase-inventory fluid storage and the same centered liquid mass
> flux with pressure-jump penalty. The manufactured study now exercises that
> storage and flux. All six use the adaptive complete liquid/facet residual
> and a same-state entropy spread; gravity has no viscosity floor or storage correction.
> The common-formulation reruns and independent inventory checks are recorded
> in `output/adaptive-eg-2026-11-04/report.md`. The canonical PDF is `build/main.pdf`.
> Reproduce a case in the MOOSE environment with
> `python tools/run_paper_examples.py CASE --output NEW_DIRECTORY`.
> Active inputs are in `examples/continuous_tau/`; the source overlay and
> reference/equation traceability are documented in `verification/adaptive_eg/`.

# Four-phase reacting mixture

Existing Overleaf manuscript with pinned research-agent infrastructure.

Run `tools/setup-agent-workflows` to install hooks and all shared skills.
See `AGENTS.md` and `.agent/maintenance.md` for authority, freeze, and limitations.
