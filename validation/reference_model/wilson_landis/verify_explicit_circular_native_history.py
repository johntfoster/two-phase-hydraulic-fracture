"""Verify native motion, damage and modal transfer and irreversible saved history."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset, chartostring


def fields(path):
    with Dataset(path) as f:
        points = np.column_stack([f['coordx'][:], f['coordy'][:]])
        conn = np.asarray(f['connect1'][:], int)-1
        names = list(chartostring(f['name_nod_var'][:]))
        nodal = {n: np.asarray(f[f'vals_nod_var{names.index(n)+1}'][:])
                 for n in ['ux', 'uy', 'd', 'pw']}
        names = list(chartostring(f['name_glo_var'][:]))
        glob = {n: np.asarray(f['vals_glo_var'][:, i])
                for i, n in enumerate(names) if n.startswith('modal_')}
        times = np.asarray(f['time_whole'][:])
    return points, conn, nodal, glob, times


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    assert not output.exists()
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    source = E/(args.case+'.json')
    run = json.loads(source.read_text())
    p = run['parameters']
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert p['stage'] == 'prescribed_pressure_loading' and p['beta_s'] == 0
    parent_path = E/(p['native_preparation_case']+'.json')
    parent = json.loads(parent_path.read_text())
    assert parent['exit_code'] == 0 and parent['library_sha256'] == run['library_sha256']
    manifest = Path(p['checkpoint_manifest'])
    for record in [run, parent, json.loads(manifest.read_text())]:
        for path, digest in record['bindings'].items():
            assert sha(path) == digest, path
    base = Path('build/reference-model/wilson-landis')
    field = base/(args.case+'.e')
    old_field = base/(p['native_preparation_case']+'.e')
    xy, conn, nod, glob, times = fields(field)
    old_xy, old_conn, old, old_glob, old_times = fields(old_field)
    np.testing.assert_array_equal(xy, old_xy)
    np.testing.assert_array_equal(conn, old_conn)
    assert len(times) > 1 and times[0] == old_times[-1] == p['start']
    assert abs(times[-1]-p['end']) < 1e-12 and np.all(np.diff(times) > 0)
    initial = {n: float(np.max(abs(nod[n][0]-old[n][-1]))) for n in nod}
    assert set(glob) == set(old_glob)
    modal = max(float(abs(glob[n][0]-old_glob[n][-1])) for n in glob)
    pressure = p['pressure_rate']*(times-p['start'])
    pressure_error = float(np.max(abs(nod['pw']-pressure[:, None])))
    decrease = float(np.min(np.diff(nod['d'], axis=0)))
    eps = 32*np.finfo(float).eps
    bound = float(max(0., -np.min(nod['d']), np.max(nod['d'])-1))
    passed = bool(max(initial.values()) < 2e-12 and modal < 2e-12
                  and decrease >= -eps and bound <= eps and pressure_error < 2e-14)
    paths = [Path(__file__), source, parent_path, manifest, field, old_field]
    result = dict(scope=__doc__, case=args.case, passed=passed,
                  all_saved_states_included=True, initial_field_errors=initial,
                  initial_modal_error=modal, minimum_damage_increment=decrease,
                  maximum_bound_violation=bound, pressure_function_error=pressure_error,
                  gates=dict(initial_field_and_modal=2e-12, damage_bound_and_decrease=eps,
                             pressure_function=2e-14),
                  loaded_equilibrium_work_or_source_figure_verified=False,
                  bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, passed, initial, modal, decrease, flush=True)
    assert passed, 'Preserve failed native transfer/history evidence.'


if __name__ == '__main__':
    main()
