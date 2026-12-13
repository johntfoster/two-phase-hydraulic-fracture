"""Measure quadrature resolution of retained compression in a damaged seed cell."""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import elastic
from verify_fracture_transport import shapes


def diagnose(name, element_id=0):
    file = Path('validation/evidence/reference-model')/(name+'.json')
    run = json.loads(file.read_text())
    p = run['parameters']
    exodus = Path('build/reference-model/wilson-landis')/(name+'.e')
    with Dataset(exodus) as mesh:
        names = list(chartostring(mesh['name_nod_var'][:]))
        ids = np.asarray(mesh['elem_num_map'][:])-1
        e = int(np.flatnonzero(ids == element_id)[0])
        conn = np.asarray(mesh['connect1'][e])-1
        xy = np.array([mesh['coordx'][:], mesh['coordy'][:]]).T[conn]
        u = np.stack([np.asarray(mesh[f'vals_nod_var{names.index(v)+1}'][-1])[conn] for v in ('ux', 'uy')], axis=-1)
        d = np.asarray(mesh[f'vals_nod_var{names.index("d")+1}'][-1])[conn[:4]]
        time = float(mesh['time_whole'][-1])
    assert np.max(abs(d-1)) < 1e-12, 'This diagnostic isolates a fully damaged cell'
    widths = xy[:4].max(axis=0)-xy[:4].min(axis=0)
    records = []
    for count in (3, 4, 5, 6, 8, 12, 24):
        points, weights = np.polynomial.legendre.leggauss(count)
        integral, minimum_J, minimum_strain, negative_volume = 0., 1., 0., 0.
        for x, wx in zip(points, weights):
            for y, wy in zip(points, weights):
                _, g2, _, _ = shapes(x, y, 2.)
                F = np.eye(3)
                F[:2, :2] += u.T@(g2*2/widths)
                J = np.linalg.det(F)
                strain = .5*np.log(np.linalg.eigvalsh(F.T@F))
                energy = elastic(F, 1., p['G'], p['K'], 1.01)
                integral += wx*wy*energy/4
                minimum_J = min(minimum_J, float(J))
                minimum_strain = min(minimum_strain, float(np.min(strain)))
                # At d=1 the mineral volume is exactly one. Negative pore
                # samples diagnose the accepted field; they are not valid states.
                if J < p['reference_solid_fraction']:
                    negative_volume += wx*wy/4
        records.append(dict(points_per_axis=count, mean_retained_compression_energy=float(integral),
                            minimum_J=minimum_J, minimum_principal_log_strain=minimum_strain,
                            quadrature_weight_fraction_with_negative_pore=negative_volume))
    result = dict(scope='Quadrature of the same final accepted fully damaged Q2 seed field; no new solve or admissibility repair',
        case=name, execution_exit_code=run['exit_code'], time=time, element_global_id=element_id,
        bounds=[xy[:4].min(axis=0).tolist(), xy[:4].max(axis=0).tolist()], records=records,
        energy_definition='Active finite split at d=1: retained compressive elastic energy; excludes pressure and fracture terms',
        limitation='The sampled field is inadmissible at some corners/points. Its elastic integral diagnoses under-resolution; it does not validate that field.',
        sha256={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in (file, exodus, Path(__file__), Path(__file__).resolve().parents[1]/'model.py')})
    Path('validation/evidence/reference-model', name+'-seed-quadrature.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('case')
    parser.add_argument('--element', type=int, default=0)
    args = parser.parse_args()
    diagnose(args.case, args.element)
