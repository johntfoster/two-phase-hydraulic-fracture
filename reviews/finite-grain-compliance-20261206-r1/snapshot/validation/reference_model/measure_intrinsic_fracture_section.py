"""Current transverse profiles and sampled localization in one-solid intrinsic flow.

The sampling extent is prescribed, not a physical aperture. No physical-side,
propagation-resolution or conductance acceptance follows from this diagnostic.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parent/'wilson_landis'))
from circular_mesh import shape
from section_profiles import phase_section, localization, cumulative_localization
from opening_geometry import inverse_map, MeasurementError
from model import Data, evaluate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name', required=True)
    parser.add_argument('--stations', nargs='+', type=float, required=True)
    parser.add_argument('--center-y', type=float, default=3.)
    parser.add_argument('--half-width', type=float, required=True)
    parser.add_argument('--state', type=int, default=-1)
    parser.add_argument('--order', type=int, default=8)
    parser.add_argument('--localization-method', choices=['sampled','cumulative'], default='cumulative')
    parser.add_argument('--localization-tolerance', type=float, default=1e-9)
    a = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(a.name+'.json')
    if output.exists():
        raise FileExistsError('Use a fresh diagnostic name.')
    receipt_path = E/(a.case+'.json'); run = json.loads(receipt_path.read_text()); p = run['parameters']
    assert run['exit_code']==0 and p['material_interface']=='one_solid_s_g_w' and not p['matched']
    if a.half_width <= 0:
        raise ValueError('Require a positive sampling extent.')
    m = p['material']; phases = ['g', 'w'] if p['gas'] else ['w']; indices = [0, 1] if p['gas'] else [1]
    data = Data(G=np.array([m['G'], 0.]), K=np.array([m['K'], 0.]), Ks=np.array([m['K_s'], 1.]),
        phi0=np.array([m['reference_solid_fraction'], 0.]), rho0=np.array([m['reference_density'][0], 1., *m['reference_density'][1:]]),
        fluid_bulk=np.array([1., p['water_bulk']]), Gc=np.array([m['toughness'], 0.]),
        ell=np.array([m['length'], 1.]), shape=np.array([m['degradation_shape'], 1.01]),
        capillary_offset=0., capillary_curvature=p['capillary_curvature'])
    exodus = Path('build/reference-model')/(a.case+'.e')
    with Dataset(exodus) as f:
        assert f['connect1'].elem_type=='QUAD9'
        conn = np.asarray(f['connect1'][:], dtype=int)-1
        X = np.column_stack([np.asarray(f['coordx'][:]), np.asarray(f['coordy'][:])])[conn]
        names = list(chartostring(f['name_nod_var'][:]))
        fields = ['ux','uy','d','pw','sg']+['v'+phase+axis for phase in phases for axis in ['x','y']]
        if not p['condense_solid_velocity']:
            fields += ['vsx', 'vsy']
        nod = {name:np.asarray(f[f'vals_nod_var{names.index(name)+1}'][:])[:,conn] for name in fields}
        enames = list(chartostring(f['name_elem_var'][:]))
        cell = {name:np.asarray(f[f'vals_elem_var{enames.index(name)+1}eb1'][:])
                for name in ['pressure_cell','saturation_cell'] if name in enames}
        times = np.asarray(f['time_whole'][:])
    k = a.state if a.state>=0 else len(times)+a.state
    if not 0 < k < len(times):
        raise ValueError('Select a noninitial saved state.')
    u = np.stack([nod['ux'], nod['uy']], axis=-1); current = X+u[k]
    vs = (u[k]-u[k-1])/(times[k]-times[k-1]) if p['condense_solid_velocity'] else np.stack([nod['vsx'][k],nod['vsy'][k]],axis=-1)
    velocity = np.stack([np.stack([nod['v'+phase+'x'][k],nod['v'+phase+'y'][k]],axis=-1) for phase in phases])
    tangent, normal = np.array([1.,0.]), np.array([0.,1.])
    gradient_checks = {}
    def field(e, local, point):
        xi, eta = local; N, G = shape(xi, eta)
        P = np.array([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)])/4
        B = np.array([[-(1-eta),-(1-xi)],[1-eta,-(1+xi)],[1+eta,1+xi],[-(1+eta),1-xi]])/4
        reference_gradient = G@np.linalg.inv(X[e].T@G)
        current_gradient = G@np.linalg.inv(current[e].T@G)
        F = np.eye(3); F[:2,:2] += u[k,e].T@reference_gradient
        damage = P@nod['d'][k,e,:4]
        pressure = P@nod['pw'][k,e,:4]+cell['pressure_cell'][k,e]
        saturation = P@nod['sg'][k,e,:4]+(cell['saturation_cell'][k,e] if 'saturation_cell' in cell else 0.)
        grad_damage = np.r_[(B@np.linalg.inv(X[e].T@G)).T@nod['d'][k,e,:4],0.]
        physical = evaluate(F, damage, grad_damage, pressure, saturation, data)
        phi = physical['fractions'][indices]
        intrinsic = np.einsum('n,pni->pi',N,velocity[:,e]); solid = N@vs[e]
        q = phi[:,None]*(intrinsic-solid)
        gradv = np.einsum('pni,nj->pij',velocity[:,e],current_gradient)
        gradvs = vs[e].T@current_gradient
        if e not in gradient_checks and np.max(abs(local))<.99:
            spacing = min(np.linalg.norm(current[e,i]-current[e,j]) for i,j in [(0,1),(1,2),(2,3),(3,0)])
            exact = np.einsum('i,pij,j->p',tangent,gradv,normal)
            errors = []
            for factor in [1e-4, 1e-5]:
                eps = spacing*factor
                points = [inverse_map(current[e], point+sign*eps*normal) for sign in [-1.,1.]]
                if any(value is None for value in points):
                    raise MeasurementError('Finite-difference gradient control leaves the cell.')
                values = [np.einsum('n,pni,i->p',shape(*value)[0],velocity[:,e],tangent) for value in points]
                difference = (values[1]-values[0])/(2*eps)
                absolute = float(np.max(abs(difference-exact)))
                scale = float(max(np.max(abs(exact)), np.max(abs(difference)), 1e-8))
                if absolute > 1e-10+1e-6*scale:
                    raise MeasurementError('Current-coordinate gradient finite-difference control failed.')
                errors.append(dict(step=eps,maximum_absolute_error=absolute,scale=scale))
            gradient_checks[e] = errors
        grad = np.zeros((len(phases),3,3)); grad[:,:2,:2] = gradv
        sym = (grad+grad.transpose(0,2,1))/2
        dev = sym-np.trace(sym,axis1=1,axis2=2)[:,None,None]*np.eye(3)/3
        g = -m['degradation_shape']*np.expm1(np.log((m['degradation_shape']-1)/m['degradation_shape'])*(1-damage)**2)
        mu = np.array([m['gas_viscosity'] if phase=='g' else m['water_viscosity'] for phase in phases])
        pressures = np.array([physical['pg'],physical['pw']])[indices]
        rho = np.array([data.rho0[2+i]*(1+pressures[j]/data.fluid_bulk[i] if data.fluid_bulk[i]>0 else 1.) for j,i in enumerate(indices)])
        return dict(phi=phi,q=q,vs=solid,rho=rho,pressure=pressures,
            intrinsic_velocity_normal_gradient=np.einsum('i,pij,j->p',tangent,gradv,normal),
            relative_velocity_normal_gradient=np.einsum('i,pij,j->p',tangent,gradv-gradvs,normal),
            physical_shear_heating=2*(1-g)*phi*mu*np.sum(dev*dev,axis=(1,2)))
    sections = []
    for station in a.stations:
        result = phase_section(current,[station,a.center_y],normal,[-a.half_width,a.half_width],field,order=a.order)
        samples = result['samples']; coordinates = [r['coordinate'] for r in samples]
        weights = [r['weight'] for r in samples]; ids = [r['cell'] for r in samples]
        result['phase_localization'] = {}
        cache = {}
        def section_field(cell, coordinate):
            key=(cell,float(coordinate))
            if key not in cache:
                point=np.array([station,a.center_y+coordinate])
                local=inverse_map(current[cell],point)
                if local is None:
                    raise MeasurementError('Localization inverse map failed.')
                cache[key]=field(cell,local,point)
            return cache[key]
        for j,phase in enumerate(phases):
            result['phase_localization'][phase] = {}
            for key in ['intrinsic_velocity_normal_gradient','relative_velocity_normal_gradient','physical_shear_heating']:
                if a.localization_method=='sampled':
                    measured=localization(coordinates,weights,ids,
                        [r[key][j]**2 if 'gradient' in key else r[key][j] for r in samples])
                else:
                    def density(cell,coordinate):
                        value=section_field(cell,coordinate)[key][j]
                        return value**2 if 'gradient' in key else value
                    measured=cumulative_localization(result['geometry']['chords'],density,
                        relative_tolerance=a.localization_tolerance)
                result['phase_localization'][phase][key]=measured
        result.update(current_x=station,sampling_extent_is_measured_opening=False,
                      physical_side_identification_accepted=False,excess_opening_strain_localization_measured=False,
                      damage_band_width_is_separate=True,advancing_tip_matched=False)
        sections.append(result)
    paths = [Path(__file__), Path(__file__).with_name('model.py'),receipt_path,exodus,
             Path(__file__).parent/'wilson_landis/section_profiles.py',
             Path(__file__).parent/'wilson_landis/opening_geometry.py',Path(__file__).parent/'wilson_landis/circular_mesh.py']
    output.write_text(json.dumps(dict(scope=__doc__,case=a.case,time=float(times[k]),phases=phases,
        current_gradient_finite_difference_checks=gradient_checks,constitutive_interface='one_solid_s_g_w',flow_closure='intrinsic_newtonian',aperture_multiplier=False,
        viscosity_units=p['viscosity_units'],sections=sections,physical_opening_identified=False,
        localization_quantiles=a.localization_method,localization_tolerance=a.localization_tolerance,
        physical_viscosity_propagation_verified=False,opening_resolution_item9='outstanding',
        bindings={str(v):hashlib.sha256(v.read_bytes()).hexdigest() for v in paths}),indent=2)+'\n')
    print(output)


if __name__=='__main__':
    main()
