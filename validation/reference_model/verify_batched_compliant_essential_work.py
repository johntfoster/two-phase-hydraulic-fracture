"""Compare batched boundary-lift integration with the independent scalar reader.

Use completed saved states and explicit virtual history perturbations to
exercise nonzero exterior test lifts. The perturbations are integration
controls, not application solutions or physical acceptance evidence.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import numpy as np
import essential_boundary_work as scalar
from damaged_grain_reference import evaluate
from damaged_grain_field_reference import directional, fractions_and_gradient
from verify_prepared_intrinsic_transfer import read
from batched_compliant_essential_work import Reference


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    os.sched_setaffinity(0, {6})
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    assert not output.exists()
    cases = ['solid-fluid-a11-water-n24-mpi2-r1', 'solid-fluid-a11-zero-water-n24-mpi2-r1',
             'gas-water-n24-four-step-EV-ledger-control-r1', 'scalar-last-zero-gas-water-n24-direct-r1',
             'explicit-physical-grain-graded-water-six-step-r1-audit-view',
             'explicit-zero-grain-graded-water-six-step-r1-audit-view']
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    paths = [Path(__file__), Path(scalar.__file__), Path(__file__).with_name('batched_compliant_essential_work.py'),
             Path(__file__).with_name('damaged_grain_reference.py'), Path(__file__).with_name('damaged_grain_field_reference.py')]
    controls = [E/'batched-compliant-mechanical-ledger-controls-r1.json', E/'essential-boundary-work-controls-r3.json']
    for path in controls:
        control = json.loads(path.read_text()); assert control['passed']
        for p, h in control['bindings'].items():
            assert sha(p) == h, p
    paths.extend(controls)
    original = scalar.evaluate, scalar.directional, scalar.fractions_and_gradient
    records = []
    try:
        for case in cases:
            receipt = E/(case+'.json'); run = json.loads(receipt.read_text())
            assert run['exit_code'] == 0 and run['all_ranks_library_verified']
            for p, h in run['bindings'].items():
                assert sha(p) == h, p
            parameters = run['parameters']; beta = parameters['beta_s']
            field = Path('build/reference-model')/(case+'.e')
            before = sha(field); saved = read(field)
            conn = saved['conn']; X = saved['points'][conn]
            u = np.stack([saved['nod']['ux'][:, conn], saved['nod']['uy'][:, conn]], axis=-1)
            damage = saved['nod']['d'][:, conn[:, :4]]
            pw = saved['nod']['pw'][:, conn[:, :4]]+saved['cell']['pressure_cell'][:, :, None]
            S = saved['nod']['sg'][:, conn[:, :4]]
            if 'saturation_cell' in saved['cell']:
                S = S+saved['cell']['saturation_cell'][:, :, None]
            phases = ['g', 'w'] if parameters['gas'] else ['w']
            velocity = {f:np.stack([saved['nod']['v'+f+'x'][:, conn], saved['nod']['v'+f+'y'][:, conn]], axis=-1) for f in phases}
            boundary = np.any((abs(X) < 1e-12)|(abs(X-6) < 1e-12), axis=-1)
            def physical(F, d, q, p, S, data):
                result = evaluate(F, d, q, p, S, data, beta); result['pw'] = p
                return result
            scalar.evaluate = physical
            scalar.directional = lambda *v:directional(*v, beta_s=beta)
            scalar.fractions_and_gradient = lambda *v:fractions_and_gradient(*v, beta_s=beta)
            reference = Reference(X, parameters, beta)
            k = len(saved['times'])-1; dt = saved['times'][k]-saved['times'][k-1]
            for amplitude in [0., 1e-6]:
                additional = np.stack([np.sin(X[:, :, 1]+.3)*np.cos(X[:, :, 0]+.2),
                                       np.cos(X[:, :, 1]-.1)*np.sin(X[:, :, 0]+.5)], axis=-1)
                additional = np.where(boundary[:, :, None], amplitude*additional, 0.)
                old = u[k-1]-dt*additional
                arguments = (u[k], old, damage[k], pw[k], S[k], {f:v[k] for f, v in velocity.items()}, dt)
                expected = scalar.work(X, *arguments, parameters)
                actual = reference.work(*arguments)
                assert expected['support_cells'] == actual['support_cells']
                keys = ['material_lift_work', 'pressure_volume_lift_work', 'pressure_facet_lift_work',
                        'negative_drag_lift_work', 'essential_test_work']
                error = max(abs(actual[key]-expected[key]) for key in keys)
                scale = max(sum(abs(expected[key]) for key in keys[:-1]), 1e-20)
                assert error/scale < 1e-10, (case, amplitude, error/scale)
                if amplitude:
                    assert actual['support_cells'] and actual['essential_test_work'] != 0.
                records.append(dict(case=case, beta_s=beta, virtual_exterior_velocity_amplitude=amplitude,
                    original_saved_state=amplitude == 0., maximum_absolute_work_difference=error,
                    normalized_work_difference=error/scale, scalar=expected, batched=actual))
                print(case, amplitude, error/scale, flush=True)
            assert sha(field) == before
            paths.extend([receipt, field])
    finally:
        scalar.evaluate, scalar.directional, scalar.fractions_and_gradient = original
    output.write_text(json.dumps(dict(scope=__doc__, passed=True, records=records,
        normalized_comparison_gate=1e-10, solution_bytes_unchanged=True,
        virtual_perturbations_are_not_physical_solutions=True,
        physical_work_acceptance_established=False, physical_opening_resolution_verified=False,
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, 'passed', flush=True)


if __name__ == '__main__':
    main()
