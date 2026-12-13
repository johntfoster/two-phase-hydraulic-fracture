"""Evaluate every original static equation on the saved split-initializer state.

Report the original independent state gates without claiming monolithic
solver convergence or changing the preparation acceptance protocol.
"""
from pathlib import Path
import argparse
import json
import os
import sys

import numpy as np
from netCDF4 import Dataset, chartostring
from evaluate_preparation_snapshot_r1 import assemble
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--name', required=True)
    parser.add_argument('--cpu', type=int, required=True)
    args = parser.parse_args()
    os.sched_setaffinity(0, {args.cpu})
    os.nice(10)
    E = Path('validation/evidence/reference-model')
    name = args.name
    output = E / (name + '.json')
    assert not output.exists()
    control = E / 'moving-water-static-snapshot-reader-control-r1.json'
    known = checked(control)
    assert known['diagnostic_completed'] and known['original_equilibrium_control_exact']
    case = args.case
    receipt = E / (case + '.json')
    run = checked(receipt)
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert run['parameters']['stage'] == 'static_partial_block_initializer'
    field = Path('build/reference-model') / (case + '.e')
    assert sha(field) == run['bindings'][str(field)]
    with Dataset(field) as f:
        points = np.column_stack([f['coordx'][:], f['coordy'][:]])
        conn = np.asarray(f['connect1'][:], int) - 1
        names = list(chartostring(f['name_nod_var'][:]))
        values = {name: np.asarray(f['vals_nod_var' + str(names.index(name) + 1)][-1])
                  for name in ['ux', 'uy', 'd', 'pw', 'sg']}
    assert np.max(abs(values['pw'])) == np.max(abs(values['sg'])) == 0
    result = assemble(points, conn, np.column_stack([values['ux'], values['uy']]),
        values['d'], run['parameters']['material'], run['parameters']['beta_s'])
    compiled = float(run['history'][-1]['energy'])
    relative_energy_error = abs(result['energy'] / compiled - 1)
    gates = dict(force=result['force_gate_passed'], damage_KKT=result['damage_KKT_gate_passed'],
        energy=relative_energy_error < 1e-10, damage_bounds=result['damage_bounds_passed'],
        fixed_seed=result['fixed_seed_error'] < 1e-12,
        rigid_pins=result['maximum_pin_displacement_error'] < 1e-12,
        sampled_domain=all(row['passed'] for row in result['sampled_domain'].values()))
    paths = [Path(__file__), control, receipt, field,
        Path('validation/reference_model/evaluate_preparation_snapshot_r1.py'),
        Path('validation/reference_model/verify_traction_free_preparation_equilibrium_r2.py')]
    output.write_text(json.dumps(dict(scope=__doc__, diagnostic_completed=True, case=case,
        all_original_field_rows_evaluated=True, independent_state=result,
        compiled_energy=compiled, relative_compiled_energy_error=relative_energy_error,
        selected_original_state_gates=gates, all_selected_original_state_gates_passed=all(gates.values()),
        monolithic_solver_convergence_established=False, preparation_protocol_changed=False,
        physical_initialization_qualified=False, physical_opening_gate9_qualified=False,
        bindings={str(path): sha(path) for path in paths}), indent=2) + '\n')
    print(output, gates, result['free_displacement_residual_divided_by_G'],
          result['damage_KKT_divided_by_reference_effective_Gc'], flush=True)


if __name__ == '__main__':
    main()
