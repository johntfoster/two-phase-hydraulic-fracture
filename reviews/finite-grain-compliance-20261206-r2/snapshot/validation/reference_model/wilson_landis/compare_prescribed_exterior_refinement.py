"""Time and curved-mesh sensitivity of the prescribed-exterior coupled ramp."""
from pathlib import Path
import argparse
import json
import numpy as np
from compare_loaded_exterior_checks import sha, total_trace_modes
from compare_circular_moving_controls import moving_fields


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    runtime = Path('.agent-runtime/reference-model/wilson-landis') / args.name
    output = Path('validation/evidence/reference-model') / (args.name + '.json')
    assert not output.exists() and not runtime.exists()
    runtime.mkdir(parents=True)
    cases = [
        ('circular-prescribed-exterior-n2-r1', 'circular-prescribed-exterior-n2-balance-r1'),
        ('circular-prescribed-exterior-n2-halfstep-r1', 'circular-prescribed-exterior-n2-halfstep-balance-r1'),
        ('circular-prescribed-exterior-n2-quarterstep-r1', 'circular-prescribed-exterior-n2-quarterstep-balance-r1'),
        ('circular-prescribed-exterior-n4-halfstep-r1', 'circular-prescribed-exterior-n4-halfstep-balance-r1')]
    records, bindings = [], {}
    E = output.parent
    for case, audit in cases:
        rp, ap = E / (case + '.json'), E / (audit + '.json')
        run, balance = json.loads(rp.read_text()), json.loads(ap.read_text())
        assert run['exit_code'] == 0 and balance['passed'] and balance['case'] == case
        assert all(sha(p) == h for p,h in run['bindings'].items())
        # Earlier audit producers are archived; their receipts remain immutable.
        for p,h in balance['bindings'].items():
            if p.endswith('verify_prescribed_exterior_balance.py'):
                assert h in [sha(p), sha(Path('reviews/circular-boundary-20261204-r1/snapshot')/Path(p).resolve().relative_to(Path.cwd()))]
            else:
                assert sha(p) == h, p
        data, times = moving_fields(case)
        mesh = runtime / (case + '.msh')
        modes = total_trace_modes(case, data, mesh)
        records.append(dict(case=case, cells=run['parameters']['cells'], dt=run['parameters']['dt'],
                            total_displacement_modes=modes[:3].tolist(),
                            maximum_combined_energy_defect=balance['maximum_combined_energy_balance_defect']))
        for path in [rp, ap, mesh]:
            bindings[str(path)] = sha(path)
    modes = np.array([r['total_displacement_modes'] for r in records])
    changes = dict(first_time_halving=((modes[1]-modes[0])/modes[0]).tolist(),
                   second_time_halving=((modes[2]-modes[1])/modes[1]).tolist(),
                   spatial_20_to_80_cells_at_dt_0p005=((modes[3]-modes[1])/modes[1]).tolist(),
                   successive_time_increment_ratio=(abs(modes[2]-modes[1])/abs(modes[1]-modes[0])).tolist())
    bindings[str(Path(__file__))] = sha(__file__)
    for name in ['compare_loaded_exterior_checks.py', 'compare_circular_moving_controls.py', 'circular_mesh.py']:
        path = Path(__file__).with_name(name); bindings[str(path)] = sha(path)
    output.write_text(json.dumps(dict(scope=__doc__, passed_ledger_gates=True, records=records,
        changes=changes, temporal_accuracy_established=False,
        interpretation='The second halving reduces the total nonuniform-mode changes to about3%; the mesh change at the shared time step is smaller. These are short fixed-damage sensitivity controls, not a completed temporal/radius/mode/source-figure convergence study.',
        bindings=bindings), indent=2)+'\n')
    print(output, json.dumps(changes), flush=True)


if __name__ == '__main__':
    main()
