"""Measure seed-connected straight tips allowing rigid vertical translation.

Use the existing Q1 ridge thresholds and Q2 deformation map. A snapshot
measurement does not establish completed execution, closed work or resolved
opening flow. Straight horizontal symmetry is an explicit restriction.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from netCDF4 import Dataset, chartostring
from accepted_history_snapshot import require_closed_history_data
from straight_fracture_tips import connected_interval
from transverse_mesh import rectangular_layout, reference_shapes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--name', required=True)
    parser.add_argument('--domain-gate', required=True)
    parser.add_argument('--straight-horizontal-symmetry', action='store_true', required=True)
    parser.add_argument('--reference-tips')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    assert not output.exists()
    receipt = E/(args.case+'.json')
    run = json.loads(receipt.read_text())
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    assert run['parameters']['material_interface'] == 'one_solid_s_g_w'
    domain_path = E/(args.domain_gate+'.json')
    control_path = E/'straight-ridge-tip-controls-r2.json'
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for path in [domain_path, control_path]:
        record = json.loads(path.read_text())
        assert record['passed']
        for p, digest in record['bindings'].items():
            assert sha(p) == digest, p
    assert json.loads(domain_path.read_text())['case'] == args.case
    field = Path('build/reference-model')/(args.case+'.e')
    before = sha(field)
    with Dataset(field) as data:
        conn = np.asarray(data['connect1'][:], dtype=int)-1
        assert conn.shape[1] == 9
        X = np.column_stack([np.asarray(data['coordx'][:]), np.asarray(data['coordy'][:])])[conn]
        names = list(chartostring(data['name_nod_var'][:]))
        times = np.asarray(data['time_whole'][:])
        nod = {}
        for name in ['ux', 'uy', 'd']:
            values = data[f'vals_nod_var{names.index(name)+1}'][:][:, conn]
            assert not np.any(np.ma.getmaskarray(values)) and np.all(np.isfinite(values))
            nod[name] = np.asarray(values)
    assert np.all(np.diff(times) > 0)
    assert abs(times[-1]-run['parameters']['end']) < 1e-12
    layout = rectangular_layout(X)
    x = layout['x_edges']
    count = len(x)-1
    centers = np.flatnonzero(abs(layout['y_edges']-3.) < 1e-12)
    assert len(centers) == 1 and 0 < centers[0] < len(layout['y_edges'])-1
    row = [layout['grid'][(i, int(centers[0]))] for i in range(count)]
    centreline_y = nod['uy'][:, row][:, :, [0, 4, 1]].reshape(len(times),-1)
    centreline_span = np.ptp(centreline_y,axis=1)
    assert np.max(centreline_span) < 1e-9
    initial, history = {}, []
    for k, time in enumerate(times):
        damage = np.r_[[nod['d'][k, e, 0] for e in row], nod['d'][k, row[-1], 1]]
        records = []
        for threshold in [.25, .5, .75]:
            result = connected_interval(x, damage, threshold, 3.)
            reference = result['reference_interval']
            current = []
            for point in reference:
                i = min(int(np.searchsorted(x, point, side='right')-1), count-1)
                e = row[i]
                xi = 2*(point-x[i])/layout['widths'][e]-1
                N = reference_shapes(X[e], xi, -1.)[0]
                u = np.column_stack([nod['ux'][k, e], nod['uy'][k, e]])
                current.append((N@(X[e]+u)).tolist())
            if k == 0:
                initial[threshold] = reference
            result.update(
                current_tips=current,
                current_tip_separation=current[1][0]-current[0][0],
                reference_tip_growth=[initial[threshold][0]-reference[0], reference[1]-initial[threshold][1]],
                tip_advection=[current[j][0]-reference[j] for j in [0, 1]])
            records.append(result)
        history.append(dict(time=float(time), thresholds=records))
    paths = [Path(__file__), receipt, field, domain_path, control_path,
             Path(__file__).with_name('accepted_history_snapshot.py'),
             Path(__file__).with_name('straight_fracture_tips.py'),
             Path(__file__).with_name('transverse_mesh.py'),
             Path(__file__).parent/'wilson_landis/circular_mesh.py']
    reference_verified = False
    if args.reference_tips:
        reference_path = E/(args.reference_tips+'.json')
        reference = json.loads(reference_path.read_text())
        for p, digest in reference['bindings'].items():
            assert sha(p) == digest, p
        assert reference['history'] == history, 'Completed-case measurement differs.'
        paths.append(reference_path)
        reference_verified = True
    assert sha(field) == before
    result = dict(
        scope=__doc__, case=args.case, history=history,
        straight_horizontal_symmetry_explicit=True,\
        centreline_vertical_displacement_span=centreline_span.tolist(),\
        rigid_vertical_translation_allowed=True,
        ridge_convention='seed-connected Q1 damage threshold on the symmetric reference centerline; current tips use Q2 displacement',
        reference_geometry='actual_affine_QUAD9_rectangles',
        accepted_history_snapshot=run.get('accepted_history_snapshot', False),
        source_run_completion_verified=False,
        full_physics_acceptance_verified=False,
        snapshot_restart_qualified=False,
        completed_reference_history_exactly_reproduced=reference_verified,
        current_arclength_for_bent_cracks_established=False,
        opening_resolution_item9='outstanding',
        bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, 'last state', history[-1], flush=True)


if __name__ == '__main__':
    main()
