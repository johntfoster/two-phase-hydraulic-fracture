"""Enforce explicit true-residual convergence with short restarted FGMRES.

Use the third isolated cohort's optional convergence callback and restart
after ten Krylov vectors. Retain the declared 1e-11 relative and 1e-16
absolute linear tolerances, original nonlinear tolerances and damage bounds.
The field and independent balance gates remain unchanged.
"""
from pathlib import Path
import hashlib
import sys
import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_refined_vi_schur_fracture as entry


def main():
    old_render, old_run = workflow.render, mpi_case_runner.run
    manifest = Path('.agent-runtime/vi-field-split-cohort-r3/source-manifest-r1.json')

    def render(parts, tail):
        if 'pw' in parts['Variables']:
            marker = '    type = VIReducedFieldSplitPreconditioner\n'
            assert tail.count(marker) == 1
            tail = tail.replace(marker, marker+'    enforce_true_linear_residual = true\n')
            values = " 1000 100 unpreconditioned right refine_always'"
            assert tail.count(values) == 1
            tail = tail.replace(values, " 1000 10 unpreconditioned right refine_always'")
        return old_render(parts, tail)

    def run(app, deck, base, runtime, name, parameters):
        source = Path(__file__).resolve()
        params = dict(parameters,
                      preceding_true_convergence_entrypoint=parameters['mpi_entrypoint_source'],
                      mpi_entrypoint_source=str(source),
                      mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                      true_convergence_scope=__doc__,
                      vi_field_split_cohort_manifest=str(manifest),
                      vi_field_split_cohort_manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest(),
                      enforce_true_linear_residual=parameters['stage'] == 'coupled_loading',
                      krylov_restart=10 if parameters['stage'] == 'coupled_loading' else None)
        return old_run(app, deck, base, runtime, name, params)

    workflow.render, mpi_case_runner.run = render, run
    if '--app' not in sys.argv:
        sys.argv += ['--app', '.agent-runtime/vi-field-split-cohort-r3/moose_app/four_phase_fracture-opt']
    entry.main()


if __name__ == '__main__':
    main()
