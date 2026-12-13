"""Measure side-trace and current-cell diagnostics in saved symmetric QUAD9 fields.

Quarter-domain reflection must be explicitly authorized by the command. This
driver records fit sensitivity and failed/closed candidates. It does not certify
side identification, flow resolution or a propagating physical-viscosity range.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json

from netCDF4 import Dataset, chartostring
import numpy as np
from scipy.optimize import brentq

from circular_mesh import shape
from opening_geometry import (MeasurementError, cell_chords, inverse_map,
                              mesh_section, side_traces)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('case')
    p.add_argument('--name', required=True)
    p.add_argument('--quarter-reflection', action='store_true', required=True)
    p.add_argument('--stations', nargs='+', type=float, required=True)
    p.add_argument('--state', type=int, default=-1)
    p.add_argument('--sample-limit', type=float, default=16.)
    a = p.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(a.name+'.json')
    profile_path = Path('build/reference-model/wilson-landis')/(a.name+'-samples.csv')
    if output.exists() or profile_path.exists():
        raise FileExistsError('Use a fresh diagnostic name.')
    run_path = E/(a.case+'.json')
    run = json.loads(run_path.read_text())
    assert run['exit_code']==0 and run['parameters']['material_interface']=='one_solid_s_g_w'
    exodus = Path('build/reference-model/wilson-landis')/(a.case+'.e')
    with Dataset(exodus) as f:
        names = list(chartostring(f['name_nod_var'][:]))
        reference = np.column_stack([f['coordx'][:], f['coordy'][:]])
        conn = np.asarray(f['connect1'][:], dtype=int)-1
        assert conn.shape[1]==9 and np.min(reference[:, 1])>=-1e-12
        times = np.asarray(f['time_whole'][:])
        k = a.state if a.state>=0 else len(times)+a.state
        if not 0<=k<len(times):
            raise IndexError('Saved state is unavailable.')
        displacement = [f[f'vals_nod_var{names.index(n)+1}'][k] for n in ['ux', 'uy']]
        if any(np.any(np.ma.getmaskarray(v)) for v in displacement):
            raise MeasurementError('Missing saved displacement values.')
        u = np.column_stack([np.asarray(v) for v in displacement])
        damage = np.asarray(f[f'vals_nod_var{names.index("d")+1}'][k])
    assert np.max(abs(u[abs(reference[:, 1])<1e-12, 1]))<1e-10
    current = reference+u
    # Reflection and local eta reversal preserve positive cell orientation.
    permutation = np.array([3, 2, 1, 0, 6, 5, 4, 7, 8])
    reflected = current[conn][:, permutation]*np.array([1., -1.])
    full_cells = np.concatenate([current[conn], reflected])
    records, samples = [], []
    for station in a.stations:
        cuts = []
        for e, nodes in enumerate(reference[conn]):
            for lo, hi in cell_chords(nodes, [station, 0.], [0., 1.]):
                cuts.append((lo, hi, e))
        cuts.sort()

        def sample(y):
            candidates = [e for lo, hi, e in cuts if lo-1e-10<=y<=hi+1e-10]
            if not candidates:
                raise MeasurementError('Reference side sample lies outside the mesh.')
            e = candidates[0]
            z = inverse_map(reference[conn[e]], [station, y])
            if z is None:
                raise MeasurementError('Reference side-sample inversion failed.')
            N = shape(*z)[0]
            xi, eta = z
            Q1 = np.array([(1-xi)*(1-eta), (1+xi)*(1-eta),
                           (1+xi)*(1+eta), (1-xi)*(1+eta)])/4
            return N@u[conn[e]], float(Q1@damage[conn[e, :4]])

        r = np.linspace(0, a.sample_limit, 321)
        upper = [sample(y) for y in r]
        displacement = np.array([v[0] for v in upper])
        d = np.array([v[1] for v in upper])
        signed_r = np.concatenate([-r[:0:-1], r])
        signed_u = np.concatenate([displacement[:0:-1]*[1., -1.], displacement])
        signed_d = np.concatenate([d[:0:-1], d])
        for y, value, alpha in zip(signed_r, signed_u, signed_d):
            samples.append([station, float(times[k]), y, *value, alpha])
        candidates = []
        for degree in [1, 2]:
            for threshold in [.025, .05, .1]:
                for window in [(6., 10.), (8., 12.), (10., 16.)]:
                    try:
                        result = side_traces(signed_r, signed_u, signed_d, [0., 1.],
                                             degree=degree, damage_threshold=threshold, window=window)
                        if result['opening']>0:
                            origin = np.array([station, 0.])+(np.array(result['plus']['trace'])+
                                                              result['minus']['trace'])/2
                            result['current_mesh'] = mesh_section(full_cells, origin, [0., 1.],
                                [-result['opening']/2, result['opening']/2])
                        candidates.append(result)
                    except MeasurementError as error:
                        candidates.append(dict(degree=degree, damage_threshold=threshold,
                                               reference_window=list(window), error=str(error)))
        widths = []
        for threshold in [.1, .5, .9]:
            crossings = []
            for lo, hi, dl, dh in zip(r[:-1], r[1:], d[:-1], d[1:]):
                if dl>=threshold>dh:
                    y = brentq(lambda v:sample(v)[1]-threshold, lo, hi, xtol=1e-13)
                    value = sample(y)[0]
                    crossings.append(2*(y+value[1]))
            widths.append(dict(damage_threshold=threshold,
                               current_widths=crossings, ambiguous=len(crossings)!=1))
        openings = [c['opening'] for c in candidates if 'opening' in c]
        records.append(dict(reference_station=station, time=float(times[k]),
            fit_candidates=candidates, opening_fit_minimum=min(openings) if openings else None,
            opening_fit_maximum=max(openings) if openings else None,
            damage_band_widths=widths, physical_side_identification_accepted=False,
            advancing_tip_matched=False, velocity_and_heating_localization_measured=False))
    with profile_path.open('w') as f:
        writer = csv.writer(f)
        writer.writerow(['reference_x', 'time', 'reference_y', 'ux', 'uy', 'damage'])
        writer.writerows(samples)
    paths = [Path(__file__), Path(__file__).with_name('opening_geometry.py'),
             Path(__file__).with_name('circular_mesh.py'), exodus, run_path, profile_path]
    output.write_text(json.dumps(dict(scope=__doc__, case=a.case, records=records,
        quarter_reflection_explicit=True, source_matched_published_correction=bool(
            run['parameters'].get('apparent_viscosity_geometry')),
        opening_resolution_item9='outstanding', physical_viscosity_range_established=False,
        bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(output)
    for record in records:
        counts = [c['current_mesh']['effective_current_elements'] for c in record['fit_candidates']
                  if 'current_mesh' in c]
        print(record['reference_station'], 'opening candidate interval',
              record['opening_fit_minimum'], record['opening_fit_maximum'],
              'effective current elements', [min(counts), max(counts)] if counts else None)


if __name__=='__main__':
    main()
