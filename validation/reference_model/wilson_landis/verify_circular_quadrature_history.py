"""Native continuity and loading for the explicitly changed-quadrature prefix.

Retain the original transfer/loading/uniformity/bound tolerances. Field parity
between different quadrature equations is an observable, not a replay gate.
Independent equilibrium and work are still required before comparisons.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset, chartostring
from verify_explicit_circular_native_history import fields


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    assert not output.exists()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    source = E/(args.case+'.json')
    run = json.loads(source.read_text())
    p = run['parameters']
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert p['stage'] == 'opening_control_loading' and p['beta_s'] == 0
    assert p['quadrature_order'] == 'ELEVENTH' and p['quadrature_type'] == 'GAUSS'
    assert p.get('reference_pressure_case') == 'circular-energy-normalized-opening-replay-r1'
    qualification = Path('provenance/circular-sixpoint-preparation-acceptance-20261207-r1.json')
    proof = json.loads(qualification.read_text()); assert proof['passed'] and proof['case'] == p['native_preparation_case']
    for source, digest in proof['bindings'].items(): assert sha(source) == digest, source
    parent_path = E/(p['native_preparation_case']+'.json')
    parent = json.loads(parent_path.read_text())
    checkpoint = Path(p['checkpoint_manifest'])
    assert parent['exit_code'] == 0 and parent['library_sha256'] == run['library_sha256']
    for record in [run, parent, json.loads(checkpoint.read_text())]:
        for path, digest in record['bindings'].items():
            assert sha(path) == digest, path
    B = Path('build/reference-model/wilson-landis')
    field, old_field = B/(args.case+'.e'), B/(p['native_preparation_case']+'.e')
    x, conn, nod, glob, times = fields(field)
    old_x, old_conn, old, old_glob, old_times = fields(old_field)
    np.testing.assert_array_equal(x, old_x)
    np.testing.assert_array_equal(conn, old_conn)
    assert len(times) > 1 and times[0] == old_times[-1] == p['start']
    assert abs(times[-1]-p['end']) < 1e-12 and np.all(np.diff(times) > 0)
    initial = max(float(np.max(abs(nod[n][0]-old[n][-1]))) for n in nod)
    modal = max(float(abs(glob[n][0]-old_glob[n][-1])) for n in glob)
    with Dataset(field) as f:
        names = list(chartostring(f['name_glo_var'][:]))
        pressure = np.asarray(f['vals_glo_var'][:, names.index('pressure_load')])
    node = np.flatnonzero((abs(x[:, 0]) < 1e-12) & (abs(x[:, 1]-2.) < 1e-12))
    assert len(node) == 1
    actual = nod['uy'][:, node[0]]
    if 'opening_target_times' in p:
        target = np.interp(times, p['opening_target_times'], p['opening_target_values'])
    else:
        target = p['prepared_control_opening']+p['opening_rate']*(times-p['start'])
    constraint = float(np.max(abs(actual-target)))
    uniform = float(np.max(abs(nod['pw']-pressure[:, None])))
    decrease = float(np.min(np.diff(nod['d'], axis=0)))
    bound = float(max(0., -np.min(nod['d']), np.max(nod['d'])-1))
    eps = 32*np.finfo(float).eps
    passed = initial < 2e-12 and modal < 2e-12 and constraint < 2e-12 and uniform < 2e-14 and decrease >= -eps and bound <= eps
    paths = [Path(__file__), source, parent_path, checkpoint, field, old_field, qualification,
             Path(__file__).with_name('verify_explicit_circular_native_history.py')]
    parity = None
    if p.get('reference_pressure_case'):
        reference = E/(p['reference_pressure_case']+'.json')
        r = json.loads(reference.read_text())
        assert r['exit_code'] == 0
        for path, digest in r['bindings'].items():
            assert sha(path) == digest, path
        reference_field = B/(p['reference_pressure_case']+'.e')
        rx, rc, rn, rg, rt = fields(reference_field)
        np.testing.assert_array_equal(x, rx)
        np.testing.assert_array_equal(conn, rc)
        np.testing.assert_array_equal(times, rt)
        parity = max([float(np.max(abs(nod[n]-rn[n]))) for n in nod]
                     +[float(np.max(abs(glob[n]-rg[n]))) for n in glob])
        assert r['parameters']['quadrature_order'] == 'FIFTH' and r['parameters']['quadrature_type'] == 'GAUSS'
        for key in ['G', 'K', 'K_s', 'reference_solid_fraction', 'Gc', 'ell_s', 'radius', 'modes', 'opening_scale', 'beta_s', 'half_length', 'spacing', 'damage_residual_scale']:
            assert p[key] == r['parameters'][key], key
        # Changed quadrature defines a different discrete equilibrium; retain
        # this measured difference without imposing equivalent-field parity.
        paths += [reference, reference_field]
    output.write_text(json.dumps(dict(passed=bool(passed), scope=__doc__, case=args.case,
        initial_field_error=initial, initial_modal_error=modal, maximum_opening_constraint_error=constraint,
        maximum_uniform_pressure_error=uniform, minimum_damage_increment=decrease,
        maximum_bound_violation=bound, changed_quadrature_field_and_modal_difference=parity,
        equivalent_field_parity_applicable=False, independent_force_and_work_required=True,
        all_saved_states_included=True, pressure_peak_or_loaded_work_verified=False,
        gates=dict(initial_field_modal_and_constraint=2e-12, uniform_pressure=2e-14,
                   damage_bound_and_decrease=eps),
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(output, passed, initial, constraint, parity, flush=True)
    assert passed, 'Preserve failed native opening/history parity.'


if __name__ == '__main__':
    main()
