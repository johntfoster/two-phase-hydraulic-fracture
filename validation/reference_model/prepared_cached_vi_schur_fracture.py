"""Cache fixed full fields and remap the current reduced-space Schur indices.

The separate application cohort adds only an algebraic preconditioner to the
frozen compliance source. Original damage bounds and all residual equations
are retained. Require small-case field, true-residual and balance gates before
refined or two-fluid adoption.
"""
from pathlib import Path
import hashlib
import sys
import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_schur_compliant_fracture as entry


def main():
    old_render, old_run = workflow.render, mpi_case_runner.run
    manifest = Path('.agent-runtime/vi-field-split-cohort-r2/source-manifest-r1.json')

    def render(parts, tail):
        if 'pw' in parts['Variables']:
            assert tail.count('    type = FSP\n') == 1
            tail = tail.replace('    type = FSP\n', '    type = VIReducedFieldSplitPreconditioner\n')
        return old_render(parts, tail)

    def run(app, deck, base, runtime, name, parameters):
        source = Path(__file__).resolve()
        params = dict(parameters,
                      preceding_reduced_split_entrypoint=parameters['mpi_entrypoint_source'],
                      mpi_entrypoint_source=str(source),
                      mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                      vi_reduced_split_scope=__doc__,
                      vi_field_split_cohort_manifest=str(manifest),
                      vi_field_split_cohort_manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest(),
                      bounds_and_equations_changed=False)
        return old_run(app, deck, base, runtime, name, params)

    workflow.render, mpi_case_runner.run = render, run
    if '--app' not in sys.argv:
        sys.argv += ['--app', '.agent-runtime/vi-field-split-cohort-r2/moose_app/four_phase_fracture-opt']
    entry.main()


if __name__ == '__main__':
    main()
