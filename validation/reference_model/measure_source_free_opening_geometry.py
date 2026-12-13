"""Measure initial opening candidates, current chords and damage widths.

Use immutable source-free slices and the existing qualified geometry/patch
methods. No physical-side, flow, propagation or resolution acceptance follows.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import chartostring
import measure_centered_gradient_opening as existing
import conditioned_opening_geometry as geometry
from transverse_mesh import rectangular_layout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fields', required=True)
    parser.add_argument('--station', type=float, default=3.875)
    parser.add_argument('--name', required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    field_proof = E/(args.fields+'.json'); proof = json.loads(field_proof.read_text())
    assert proof['passed'] and proof['stable_double_capture']
    case = proof['case']; control_path = Path('.agent-runtime/reference-model')/case/'input-control.json'
    control = json.loads(control_path.read_text()); p = control['parameters']
    sha = lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    controls = [E/(name+'.json') for name in ['conditioned-current-opening-map-inverse-r1',
        'centered-reference-opening-map-controls-r1', 'centered-gradient-opening-reader-controls-r1']]
    for path in [field_proof, *controls]:
        result = json.loads(path.read_text()); assert result['passed']
        for source,h in result['bindings'].items(): assert sha(source) == h, source
    snapshots = [Path(path) for path in proof['bindings'] if path.endswith('.npz')]; assert len(snapshots) == 1
    saved = np.load(snapshots[0]); prefix = 'unforced_'
    names = list(chartostring(saved[prefix+'name_nod_var']))
    conn = saved[prefix+'connect1'].astype(int)-1
    points = np.column_stack([saved[prefix+'coordx'], saved[prefix+'coordy']])
    X = points[conn]
    nod = {name:saved[prefix+f'vals_nod_var{names.index(name)+1}'][conn] for name in ['ux','uy','d']}
    u = np.stack([nod['ux'], nod['uy']], axis=-1); current = X+u
    layout = rectangular_layout(X)
    def sample(e, z):
        xi, eta = z; N, G = existing.shape(xi, eta)
        P = np.array([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)])/4
        F = np.eye(2)+u[e].T@G@np.linalg.inv((X[e]-X[e,8]).T@G)
        return N@u[e], float(P@nod['d'][e,:4]), F, existing.centered_position(N,X[e])
    def reference(point):
        key = tuple(int(np.searchsorted(layout[axis+'_edges'],point[j],side='right')-1)
                    for j,axis in enumerate(['x','y']))
        e = layout['grid'].get(key)
        if e is None: raise existing.MeasurementError('Reference sample outside mesh.')
        spacing = np.array([layout['widths'][e],layout['heights'][e]])
        return sample(e, 2*(point-X[e,0])/spacing-1)
    plan = existing.sampling_plan(p['material']['length'])
    center = np.array([args.station,3.]); check = reference(center)
    assert abs(check[0][1]) < 1e-9 and abs(check[2][1,0]) < 1e-9
    samples = np.array([center+[x,y] for x in np.linspace(-plan['tangent_half_width'],plan['tangent_half_width'],7)
                        for y in np.linspace(-plan['sample_extent'],plan['sample_extent'],321)])
    values = [reference(point) for point in samples]
    displacement = np.array([v[0] for v in values]); damage = np.array([v[1] for v in values])
    fits = []; primary = None
    for degree in [1,2]:
        for threshold in [.025,.05,.1]:
            for window in plan['normal_windows']:
                try:
                    fit = existing.fit_patches(samples,displacement,damage,center,[0.,1.],[0.,1.],
                        window,plan['tangent_half_width'],degree,threshold)
                    fits.append(fit)
                    if degree == 2 and threshold == .05 and window == plan['primary_window']: primary = fit
                except existing.MeasurementError as error:
                    fits.append(dict(degree=degree,damage_threshold=threshold,normal_window=window,error=str(error)))
    row = dict(fit_candidates=fits, physical_side_identification_accepted=False)
    openings = [fit['opening'] for fit in fits if 'opening' in fit]
    row['candidate_opening_range'] = [min(openings),max(openings)] if openings else None
    origin = center+check[0]
    if primary is not None:
        row['primary_candidate'] = primary
        origin = center+(np.array(primary['sides']['plus']['trace'])+np.array(primary['sides']['minus']['trace']))/2
        if primary['opening'] > 0:
            try: row['candidate_opening_current_geometry'] = geometry.mesh_section(current,origin,[0.,1.],[-primary['opening']/2,primary['opening']/2])
            except existing.MeasurementError as error: row['candidate_opening_current_geometry_error'] = str(error)
    row['current_section_origin'] = origin.tolist()
    try:
        section = geometry.mesh_section(current,origin,[0.,1.],[-plan['sample_extent'],plan['sample_extent']])
        def state(cell,s):
            local = geometry.inverse_map(current[cell],origin+[0.,s])
            if local is None: raise existing.MeasurementError('Current inverse map unavailable.')
            return sample(cell,local)
        row['damage_band_widths'] = existing.damage_widths(section,lambda cell,s:state(cell,s)[1])
        if primary is not None:
            def density(cell,s):
                value,alpha,F,point = state(cell,s)
                _,B = existing.background(primary,point,'plus' if point[1] >= 3 else 'minus')
                return existing.excess_normal_gradient(F,B,[0.,1.])
            row['excess_normal_strain_localization'] = existing.cumulative_localization(section['chords'],density)
    except (existing.MeasurementError,RuntimeError) as error:
        row['sampling_or_localization_error'] = str(error)
    paths = [Path(__file__),field_proof,control_path,snapshots[0],Path(existing.__file__),Path(geometry.__file__),*controls]
    record = dict(scope=__doc__, case=case, time=float(saved[prefix+'time']),
        reference_station=args.station, sampling_plan=plan, record=row,
        unit_scales_SI=p['unit_scales_SI'], minimum_reference_normal_spacing=float(min(layout['heights'])),
        values_are_nondimensional=True, propagating_stage=False, flux_or_conductance_verified=False,
        physical_opening_resolution_verified=False, item9_complete=False,
        bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(record,indent=2)+'\n')
    print(output,row['candidate_opening_range'],flush=True)


if __name__ == '__main__':
    main()
