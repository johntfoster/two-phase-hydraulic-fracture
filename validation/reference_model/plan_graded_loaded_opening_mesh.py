"""Plan graded eight/finer meshes on an audited loaded Q2 deformation.

Predict full current chords using exact parent-map restriction. The candidate
opening remains independent of damage width and flux. A new mesh requires its
own equilibrium, loading history and opening/profile convergence checks.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset
from accepted_history_snapshot import require_closed_history_data
from qualify_captured_native_checkpoint import KINDS, validate_bundle
from diagnose_static_mesh_transfer import read
from transverse_mesh import rectangular_layout
from graded_opening_mesh import graded_axis, bisect, restrict_current_grid
from nested_opening_mesh import write_grid
from conditioned_opening_geometry import inverse_map, mesh_section
from wilson_landis.circular_mesh import shape


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--opening', required=True)
    parser.add_argument('--gate-prefix', required=True)
    parser.add_argument('--tangential-subdivisions', type=int, default=1)
    parser.add_argument('--name', required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); root = Path('build/reference-model')/args.name
    assert not output.exists() and not root.exists()
    paths = []
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    def record(name):
        path = E/(name+'.json'); paths.append(path); value = json.loads(path.read_text())
        for source, digest in value.get('bindings', {}).items(): assert sha(source) == digest, source
        return value
    run = record(args.case)
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    p = run['parameters']; assert p['stage'] == 'coupled_loading' and not p['matched']
    assert p['grain_compliance_choice'] == 'physical' and p['beta_s'] == 1/p['material']['K_s']
    opening = record(args.opening); assert opening['case'] == args.case
    assert record('graded-opening-map-controls-r1')['passed']
    assert record('conditioned-current-opening-map-inverse-r1')['passed']
    gates = {kind: record(args.gate_prefix+kind+'-r1') for kind in KINDS}
    field = Path('build/reference-model')/(args.case+'.e'); paths.append(field)
    assert sha(field) == run['bindings'][str(field)] == opening['bindings'][str(field)]
    with Dataset(field) as f: times = np.asarray(f['time_whole'][:])
    validate_bundle(args.case, times.tolist(), gates)
    X, u = read(field, -1); current = X+u; layout = rectangular_layout(X)
    selected = [r for r in opening['records'] if r['time'] == float(times[-1])]
    assert selected and all('primary_candidate' in r for r in selected)
    center = 3.; reference_limits = []; smallest_opening = np.inf
    for row in selected:
        assert np.max(abs(np.asarray(row['primary_candidate']['current_normal'])-[0., 1.])) < 1e-12
        g = row['candidate_opening_current_geometry']; a = g['opening']
        assert a > 0; smallest_opening = min(smallest_opening, a)
        for distance in g['opening_interval']:
            target = np.asarray(row['current_section_origin'])+np.array([0., distance])
            found = []
            for chord in g['chords']:
                e = chord['cell']
                try: local = inverse_map(current[e], target)
                except ValueError: continue
                if local is not None and np.max(abs(local)) <= 1+1e-8:
                    value = X[e, 8]+shape(*local)[0]@(X[e]-X[e, 8])
                    found.append(float(value[1]))
            assert found, 'Opening endpoint cannot be mapped to a parent cell.'
            assert np.ptp(found) < 1e-9
            reference_limits.extend(found)
    core_half_width = 1.25*max(abs(np.asarray(reference_limits)-center))
    spacing = .95*smallest_opening/8
    assert 1 <= args.tangential_subdivisions <= 16
    x = np.unique(np.concatenate([np.linspace(lo, hi, args.tangential_subdivisions+1)
        for lo, hi in zip(layout['x_edges'][:-1], layout['x_edges'][1:])]))
    def predict(y):
        maps = restrict_current_grid(X, current, x, y)
        return [mesh_section(maps, r['current_section_origin'], [0., 1.],
                             r['candidate_opening_current_geometry']['opening_interval']) for r in selected]
    for attempt in range(10):
        y = graded_axis(layout['y_edges'], center, core_half_width, spacing)
        assert (len(x)-1)*(len(y)-1) <= 1000000
        first = predict(y)
        if min(g['effective_current_elements'] for g in first) >= 8: break
        spacing /= 2
    else: raise ValueError('Eight-element planning limit exceeded.')
    finer = bisect(y); second = predict(finer)
    assert min(g['effective_current_elements'] for g in second) >= 16
    root.mkdir(); records = []
    for target, axis, predictions in [(8, y, first), (16, finer, second)]:
        mesh = root/f'target{target}.msh'; count = write_grid(mesh, x, axis); paths.append(mesh)
        records.append(dict(target_current_elements=target, elements=count, mesh=str(mesh),
            nx=len(x)-1, ny=len(axis)-1, minimum_reference_normal_spacing=float(np.diff(axis).min()),
            predictions=[dict(reference_station=r['reference_station'], own_tip_distance=r.get('own_tip_distance'),
                              geometry=g) for r, g in zip(selected, predictions)]))
    paths += [Path(__file__), Path(__file__).with_name('graded_opening_mesh.py'),
              Path(__file__).with_name('nested_opening_mesh.py'),
              Path(__file__).with_name('transverse_mesh.py'),
              Path(__file__).with_name('conditioned_opening_geometry.py'),
              Path(__file__).with_name('qualify_captured_native_checkpoint.py'),
              Path(__file__).with_name('accepted_history_snapshot.py'),
              Path(__file__).with_name('diagnose_static_mesh_transfer.py')]
    result = dict(scope=__doc__, case=args.case, time=float(times[-1]), records=records,
        reference_core_half_width=core_half_width, all_parent_edges_preserved=True,
        nested_finer_normal_grid=True, tangential_subdivisions=args.tangential_subdivisions,
        source_full_history_mass_work_gates_passed=True, physical_side_identification_accepted=False,
        prediction_is_not_re_equilibrated_or_coupled_evidence=True,
        physical_opening_resolution_verified=False,
        bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, [(r['elements'], [g['geometry']['effective_current_elements'] for g in r['predictions']])
                   for r in records], flush=True)


if __name__ == '__main__': main()
