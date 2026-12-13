"""Explicit item10 compliance adapter for the prepared physical EG fracture.

Both stages use the same finite material, Q2 displacement, centered EG/EV and
intrinsic Newtonian flow. Old factories and mapped cohorts stay unchanged.
Preparation reuse requires the same explicit compliance and material/library.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_physical_fracture as physical
import prepared_physical_fracture_mpi as entry


def validate_reuse(receipt, choice):
    record = json.loads(Path(receipt).read_text())
    parameters = record['parameters']
    if parameters.get('grain_compliance_choice') != choice:
        raise ValueError('Preparation reuse requires the same explicit grain-compliance choice: '+str(receipt))
    material = parameters['material']
    beta = 1/material['K_s'] if choice == 'physical' else 0.
    if material.get('beta_s') != beta or parameters.get('beta_s') != beta:
        raise ValueError('Preparation compliance metadata disagree: '+str(receipt))
    if record['exit_code'] != 0:
        raise ValueError('Preparation did not complete: '+str(receipt))


def main():
    parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    parser.add_argument('--grain-compliance', choices=['zero', 'physical'], required=True)
    own, remaining = parser.parse_known_args()
    reuse = argparse.ArgumentParser(add_help=False)
    reuse.add_argument('--prepared-from'); reuse.add_argument('--preparation-initial-guess')
    stages, _ = reuse.parse_known_args(remaining)
    for case in [stages.prepared_from, stages.preparation_initial_guess]:
        if case:
            validate_reuse(Path('validation/evidence/reference-model')/(case+'.json'), own.grain_compliance)
    if '--app' not in remaining:
        remaining += ['--app', '.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt']
    original_factory = physical.generate_case
    original_render = workflow.render
    original_run = mpi_case_runner.run
    selected = {}

    def factory(path, **options):
        material = original_factory(path, **options)
        beta = 1/material['K_s'] if own.grain_compliance == 'physical' else 0.
        parts = options['components']
        parts['Materials']['active']['beta_s'] = beta
        text = Path(path).read_text()
        marker = '    type = ADReferenceDamageEnergy\n'
        assert text.count(marker) == 1
        Path(path).write_text(text.replace(marker, marker+f'    beta_s = {beta:.17g}\n'))
        selected.update(beta_s=beta, K_s=material['K_s'])
        return dict(material, beta_s=beta)

    def render(parts, tail):
        assert parts['Materials']['active']['beta_s'] == selected['beta_s']
        # Existing VI Newton/line-search controls remain identical; only expose
        # their monitor and per-stage iteration totals for the comparison.
        assert tail.count('[Executioner]\n') == 1 and '  petsc_options = ' not in tail
        tail = tail.replace('[Executioner]\n', "[Executioner]\n  petsc_options = '-snes_linesearch_monitor'\n")
        for name, kind in [('nonlinear_iterations', 'NumNonlinearIterations'), ('linear_iterations', 'NumLinearIterations')]:
            parts['Postprocessors'][name] = dict(type=kind, execute_on="'INITIAL TIMESTEP_END'")
        return original_render(parts, tail)

    def run(app, deck, base, runtime, name, parameters):
        source = Path(__file__).resolve()
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        assert parameters['material']['beta_s'] == selected['beta_s']
        params = dict(parameters, grain_compliance_choice=own.grain_compliance,
                      beta_s=selected['beta_s'], beta_s_units='inverse nondimensional pressure',
                      physical_beta_s_per_Pa=selected['beta_s']/parameters['unit_scales_SI']['pressure'],
                      compliance_adapter_source=str(source), compliance_adapter_sha256=digest,
                      compliance_equations=['eq:ct-damaged-grain-compliance', 'eq:ct-mineral-pressure-residual'],
                      pressure_solver_diagnostics='VI Newton; direct LU/MUMPS; PETSc line-search monitor; per-step nonlinear/linear iterations',
                      new_item9_opening_resolution_verified=False)
        manifest = runtime/'grain-compliance-manifest.json'
        content = json.dumps(dict(choice=own.grain_compliance, beta_s=params['beta_s'],
                                  beta_s_units=params['beta_s_units'], beta_s_per_Pa=params['physical_beta_s_per_Pa'],
                                  source=str(source), source_sha256=digest,
                                  material_library_sha256=hashlib.sha256((Path(app).resolve().parent/'lib/libfour_phase_fracture-opt.so.0').read_bytes()).hexdigest()), indent=2)+'\n'
        if manifest.exists():
            assert manifest.read_text() == content
        else:
            manifest.write_text(content)
        # The existing runner binds mpi_entrypoint_source into its receipt.
        # Keep its original entry point in metadata and bind this adapter too.
        params.update(original_mpi_entrypoint_source=params['mpi_entrypoint_source'],
                      mpi_entrypoint_source=str(source), mpi_entrypoint_sha256=digest,
                      grain_compliance_manifest=str(manifest),
                      grain_compliance_manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest())
        return original_run(app, deck, base, runtime, name, params)

    physical.generate_case = factory
    workflow.render = render
    mpi_case_runner.run = run
    sys.argv = [sys.argv[0], *remaining]
    entry.main()


if __name__ == '__main__':
    main()
