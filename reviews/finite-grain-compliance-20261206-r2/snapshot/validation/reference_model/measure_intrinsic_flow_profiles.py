"""Saved intrinsic phase profiles on independently fitted current sections.

Traces: ct-flow-relative-gradient, ct-flow-viscous-dissipation and
ct-flow-plate-limit. Candidate opening and full sampling-window results remain
separate. Conditional slit fluxes do not certify fully developed flow.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

from model import Data, evaluate
from transverse_mesh import reference_shapes
sys.path.insert(0, str(Path(__file__).resolve().parent/'wilson_landis'))
from opening_geometry import inverse_map
from section_profiles import phase_section, localization


def reconstruct(X, u, previous_u, d, pw, saturation, velocities, pressure_cell,
                saturation_cell, local, dt, material, data, phases):
    """Reconstruct current intrinsic velocity and solid-relative flux without clipping."""
    N, G, P, B, _ = reference_shapes(X, *local)
    F = np.eye(3); F[:2, :2] += u.T@G
    inverse = np.linalg.inv(F)
    pressure = float(P@pw[:4]+pressure_cell)
    S = float(P@saturation[:4]+saturation_cell)
    gradient = np.r_[B.T@d[:4], 0.]
    damage = float(P@d[:4])
    physical = evaluate(F, damage, gradient, pressure, S, data)
    if dt <= 0:
        raise ValueError('A previous accepted state is required for solid velocity.')
    vs_nodes = (u-previous_u)/dt
    vs = N@vs_nodes
    grad_vs = np.zeros((3, 3)); grad_vs[:2, :2] = vs_nodes.T@G
    grad_vs = grad_vs@inverse
    g = -material['degradation_shape']*np.expm1(
        np.log((material['degradation_shape']-1)/material['degradation_shape'])*(1-damage)**2)
    phi, flux, rho, heating, intrinsic_gradient, relative_gradient, pressures, pressure_gradient = ([] for _ in range(8))
    for phase in phases:
        i = 0 if phase == 'g' else 1
        fraction = physical['fractions'][i]
        velocity = N@velocities[phase]
        grad_v = np.zeros((3, 3)); grad_v[:2, :2] = velocities[phase].T@G
        grad_v = grad_v@inverse
        sym = (grad_v+grad_v.T)/2
        dev = sym-np.eye(3)*np.trace(sym)/3
        mu = material['gas_viscosity' if phase == 'g' else 'water_viscosity']
        p = physical['pg' if phase == 'g' else 'pw']
        dp = B.T@pw[:4]
        if phase == 'g':
            dp = dp+data.capillary_curvature*(B.T@saturation[:4])
        phi.append(float(fraction)); flux.append(fraction*(velocity-vs))
        rho.append(data.rho0[i+2]*(1+p/data.fluid_bulk[i]) if data.fluid_bulk[i] else data.rho0[i+2])
        heating.append(2*(1-g)*fraction*mu*np.sum(dev*dev))
        intrinsic_gradient.append(grad_v[0, 1]); relative_gradient.append((grad_v-grad_vs)[0, 1])
        pressures.append(p); pressure_gradient.append((np.r_[dp, 0.]@inverse)[0])
    return dict(phi=phi, q=flux, vs=vs, rho=rho, physical_shear_heating=heating,
                intrinsic_velocity_normal_gradient=intrinsic_gradient,
                relative_velocity_normal_gradient=relative_gradient,
                pressure=pressures, pressure_gradient=pressure_gradient)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--opening', required=True)
    parser.add_argument('--name', required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(args.name+'.json')
    assert not output.exists()
    run_path = E/(args.case+'.json'); run = json.loads(run_path.read_text()); p = run['parameters']; m = p['material']
    assert run['exit_code'] == 0 and p['stage'] == 'coupled_loading'
    assert p['material_interface'] == 'one_solid_s_g_w' and not p['matched']
    opening_path = E/(args.opening+'.json'); opening = json.loads(opening_path.read_text())
    assert opening['case'] == args.case and opening['straight_horizontal_symmetry_explicit']
    exodus = Path('build/reference-model')/(args.case+'.e'); digest = hashlib.sha256(exodus.read_bytes()).hexdigest()
    assert run['bindings'][str(exodus)] == digest and opening['bindings'][str(exodus)] == digest
    phases = ['g', 'w'] if p['gas'] else ['w']
    data = Data(G=np.array([m['G'], 0.]), K=np.array([m['K'], 0.]), Ks=np.array([m['K_s'], 1.]),
        phi0=np.array([m['reference_solid_fraction'], 0.]), rho0=np.array([m['reference_density'][0], 1., *m['reference_density'][1:]]),
        fluid_bulk=np.array([p.get('gas_bulk',1.),p['water_bulk']]), Gc=np.array([m['toughness'], 0.]), ell=np.array([m['length'], 1.]),
        shape=np.array([m['degradation_shape'], 1.01]), capillary_offset=p.get('capillary_offset',0.), capillary_curvature=p['capillary_curvature'])
    with Dataset(exodus) as f:
        conn = np.asarray(f['connect1'][:], int)-1
        X = np.column_stack([np.asarray(f['coordx'][:]), np.asarray(f['coordy'][:])])[conn]
        times = np.asarray(f['time_whole'][:]); names = list(chartostring(f['name_nod_var'][:]))
        element_names = list(chartostring(f['name_elem_var'][:]))
        keys = ['ux', 'uy', 'd', 'pw', 'sg']+['v'+phase+axis for phase in phases for axis in ['x', 'y']]
        fields = {n: np.asarray(f[f'vals_nod_var{names.index(n)+1}'][:])[:, conn] for n in keys}
        cells = {n: np.asarray(f[f'vals_elem_var{element_names.index(n)+1}eb1'][:]) for n in ['pressure_cell', 'saturation_cell'] if n in element_names}
    assert 'pressure_cell' in cells
    records = []
    for row in opening['records']:
        if 'primary_candidate' not in row or 'sampling_section_geometry' not in row:
            records.append(dict(time=row['time'],reference_station=row['reference_station'],available=False,
                reason='No intact-side opening candidate or current section geometry.',
                physical_side_identification_accepted=False,own_tip_distance=row.get('own_tip_distance')))
            continue
        matches = np.flatnonzero(times == row['time']); assert len(matches) == 1
        k = int(matches[0]); assert k > 0
        u = np.stack([fields['ux'][k], fields['uy'][k]], axis=-1)
        previous = np.stack([fields['ux'][k-1], fields['uy'][k-1]], axis=-1)
        velocities = {phase: np.stack([fields['v'+phase+'x'][k], fields['v'+phase+'y'][k]], axis=-1) for phase in phases}
        origin = np.array(row['current_section_origin']); current = X+u
        def point(e, local, current_point):
            return reconstruct(X[e], u[e], previous[e], fields['d'][k, e], fields['pw'][k, e], fields['sg'][k, e],
                {phase: v[e] for phase, v in velocities.items()}, cells['pressure_cell'][k, e],
                cells['saturation_cell'][k, e] if 'saturation_cell' in cells else 0., local, times[k]-times[k-1], m, data, phases)
        intervals = [('sampling_window', row['sampling_section_geometry']['opening_interval'])]
        if row['primary_candidate']['opening'] > 0:
            a = row['primary_candidate']['opening']; intervals.append(('candidate_opening', [-a/2, a/2]))
        for kind, interval in intervals:
            coarse = phase_section(current, origin, [0., 1.], interval, point, order=8)
            fine = phase_section(current, origin, [0., 1.], interval, point, order=16)
            diagnostics = []
            for i, phase in enumerate(phases):
                samples = fine['samples']; s = [v['coordinate'] for v in samples]; w = np.array([v['weight'] for v in samples]); ids = [v['cell'] for v in samples]
                density = np.array([v['phi'][i] for v in samples]); gradients = []
                for v in samples:
                    local = inverse_map(current[v['cell']], v['point'])
                    gradients.append(point(v['cell'], local, v['point'])['pressure_gradient'][i])
                mean_phi = float(w@density/sum(w)); mean_gradient = float(w@gradients/sum(w))
                mu = m['gas_viscosity' if phase == 'g' else 'water_viscosity']
                width = interval[1]-interval[0]
                diagnostics.append(dict(phase=phase, volume_flux_localization=localization(s, w, ids, [abs(v['relative_volume_flux'][i]) for v in samples]),
                    shear_heating_localization=localization(s, w, ids, [v['physical_shear_heating'][i] for v in samples]),
                    velocity_gradient_localization=localization(s, w, ids, [v['intrinsic_velocity_normal_gradient'][i]**2 for v in samples]),
                    conditional_uniform_full_open_slit_flux=-mean_phi*width**3*mean_gradient/(12*mu),
                    slit_assumptions_verified=False, slit_conditions=['physical walls identified', 'stationary solid', 'uniform fractions', 'fully open shear weight', 'negligible drag', 'fully developed no-slip flow'],
                    average_phase_fraction=mean_phi, average_along_pressure_gradient=mean_gradient))
            changes = {key: (np.asarray(fine['integrated'][key])-coarse['integrated'][key]).tolist() for key in fine['integrated']}
            records.append(dict(time=float(times[k]), reference_station=row['reference_station'], interval_kind=kind,
                sample_quadrature8_to16_integral_differences=changes, phase_diagnostics=diagnostics, profile=fine,
                advancing_tip_matched=False, physical_side_identification_accepted=False,
                **({'own_tip_distance':row['own_tip_distance']} if 'own_tip_distance' in row else {})))
    paths = [Path(__file__), run_path, opening_path, exodus, Path(__file__).with_name('model.py'), Path(__file__).with_name('transverse_mesh.py'),
        Path(__file__).parent/'wilson_landis/section_profiles.py', Path(__file__).parent/'wilson_landis/opening_geometry.py', Path(__file__).parent/'wilson_landis/circular_mesh.py']
    output.write_text(json.dumps(dict(scope=__doc__, case=args.case, phases=phases, records=records,
        viscosity_units=p['viscosity_units'], physical_viscosity_opening_range_established=False,
        opening_resolution_item9='outstanding', bindings={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
