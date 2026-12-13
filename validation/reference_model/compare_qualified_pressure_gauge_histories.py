"""Compare physical fields at matched saved times under equivalent EG gauges.

An immutable accepted-history snapshot can be the reference. Each history
must pass its own domain, phase mass, nodal and full work gates. Comparison
does not qualify a snapshot for restart or declare its parent solve complete.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from netCDF4 import Dataset, chartostring
from accepted_history_snapshot import require_closed_history_data
from transverse_mesh import reference_shapes


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def qualified(case, prefix):
    E = Path('validation/evidence/reference-model')
    receipt = E/(case+'.json')
    run = json.loads(receipt.read_text())
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    paths = [receipt]
    for suffix, marker in [('domain-r1', 'passed'), ('mass-r1', 'passed'),
                          ('damage-ledger-r1', 'normal_cone_ledger_passed'),
                          ('constrained-work-r1', 'passed'), ('fluid-work-r1', 'passed'),
                          ('fluid-constraint-work-r1', 'passed')]:
        path = E/(prefix+suffix+'.json')
        gate = json.loads(path.read_text())
        assert gate['case'] == case and gate[marker], path
        paths.append(path)
    for path in paths:
        for source, digest in json.loads(path.read_text())['bindings'].items():
            assert sha(source) == digest, source
    assert run['parameters']['gas'] == 0
    return run, paths


def fields(case):
    path = Path('build/reference-model')/(case+'.e')
    with Dataset(path) as f:
        nn, en, gn = [list(chartostring(f[k][:])) for k in
                      ['name_nod_var', 'name_elem_var', 'name_glo_var']]
        result = dict(time=np.asarray(f['time_whole'][:]),
            conn=np.asarray(f['connect1'][:], int)-1,
            points=np.column_stack([f['coordx'][:], f['coordy'][:]]),
            nodal={n:np.asarray(f[f'vals_nod_var{i+1}'][:]) for i,n in enumerate(nn)},
            cell={n:np.asarray(f[f'vals_elem_var{i+1}eb1'][:]) for i,n in enumerate(en)},
            glob=dict(zip(gn, np.asarray(f['vals_glo_var'][:]).T)))
    return result, path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference')
    parser.add_argument('case')
    parser.add_argument('--reference-gate-prefix', required=True)
    parser.add_argument('--case-gate-prefix', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    reference, paths = qualified(args.reference, args.reference_gate_prefix)
    current, more = qualified(args.case, args.case_gate_prefix)
    paths += more
    assert reference['library_sha256'] == current['library_sha256']
    for key in ['material', 'gas', 'rate', 'dt', 'source_start_time', 'well_half_width',
                'quadrature_order', 'unit_scales_SI', 'beta_s', 'water_bulk', 'condense_solid_velocity']:
        assert reference['parameters'][key] == current['parameters'][key], key
    assert current['parameters']['pressure_trial_test_space_unchanged']
    a, pa = fields(args.reference)
    b, pb = fields(args.case)
    for key in ['conn', 'points']:
        np.testing.assert_array_equal(a[key], b[key])
    matches = []
    for time in a['time']:
        candidates = np.flatnonzero(abs(b['time']-time) < 1e-12)
        assert len(candidates) == 1, (time, candidates)
        matches.append(int(candidates[0]))
    assert len(set(matches)) == len(matches)
    assert set(a['nodal']) == set(b['nodal']) and set(a['cell']) == set(b['cell'])
    b = dict(b, nodal={k:v[matches] for k,v in b['nodal'].items()},
             cell={k:v[matches] for k,v in b['cell'].items()},
             glob={k:v[matches] for k,v in b['glob'].items()})
    errors = {n:float(np.max(abs(a['nodal'][n]-b['nodal'][n]))) for n in a['nodal'] if n != 'pw'}
    errors.update({n:float(np.max(abs(a['cell'][n]-b['cell'][n]))) for n in a['cell'] if n != 'pressure_cell'})
    delta = b['nodal']['pw']-a['nodal']['pw']
    shifts = delta.mean(axis=1)
    errors['CG_shift_spatial_variation'] = float(np.max(abs(delta-shifts[:,None])))
    errors['opposite_P0_shift_defect'] = float(np.max(abs(b['cell']['pressure_cell']-a['cell']['pressure_cell']+shifts[:,None])))
    pressure = [r['nodal']['pw'][:,r['conn'][:,:4]]+r['cell']['pressure_cell'][:,:,None] for r in [a,b]]
    errors['reconstructed_pressure'] = float(np.max(abs(pressure[0]-pressure[1])))
    gradient_error = 0.
    for e, X in enumerate(a['points'][a['conn']]):
        for x,y in [(-1,-1), (1,-1), (1,1), (-1,1), (0,0)]:
            B = reference_shapes(X,x,y)[3]
            gradient_error = max(gradient_error, float(np.max(abs(
                (a['nodal']['pw'][:,a['conn'][e,:4]]-b['nodal']['pw'][:,b['conn'][e,:4]])@B))))
    errors['reconstructed_pressure_gradient'] = gradient_error
    corners = np.flatnonzero(np.linalg.norm(b['points'],axis=1) < 1e-12)
    assert len(corners) == 1 and np.max(abs(b['nodal']['pw'][:,corners])) < 1e-13
    for name in (set(a['glob']) & set(b['glob']))-{'integral_pressure_cell', 'linear_iterations', 'nonlinear_iterations'}:
        errors['global_'+name] = float(np.max(abs(a['glob'][name]-b['glob'][name])))
    maximum = max(errors.values())
    passed = maximum < 5e-11
    paths += [pa, pb, Path(__file__), Path(__file__).with_name('transverse_mesh.py'),
              Path(__file__).with_name('accepted_history_snapshot.py')]
    result = dict(passed=passed, scope=__doc__, reference=args.reference, case=args.case,
        reference_is_accepted_history_snapshot=reference.get('accepted_history_snapshot', False),
        matched_times=a['time'].tolist(), current_time_indices=matches,
        maximum_physical_field_difference=maximum, absolute_field_gate=5e-11,
        errors=errors, CG_pressure_shifts=shifts.tolist(),
        both_histories_passed_independent_mass_and_work=True,
        snapshot_restart_qualified=False, physical_opening_resolution_verified=False,
        bindings={str(p):sha(p) for p in paths})
    with output.open('x') as stream:
        stream.write(json.dumps(result, indent=2)+'\n')
    print(output, passed, maximum, flush=True)
    assert passed, 'Preserve failed gauge-aware field comparison.'


if __name__ == '__main__':
    main()
