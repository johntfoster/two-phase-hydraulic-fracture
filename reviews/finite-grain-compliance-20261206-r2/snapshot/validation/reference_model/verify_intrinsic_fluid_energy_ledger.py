"""Audit EG chemical-mass work and the stored-energy balance in sealed boxes.

Equations: ct-energy-partition, ct-pressures-potentials, ct-total-energy-integral
and active-eg-paired-rows. Temporal and EG projection remainders are retained;
this is a balance audit, not an energy-stability theorem.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from netCDF4 import Dataset, chartostring

from model import Data, evaluate
from transverse_mesh import reference_shapes,rectangular_layout


def audit(case, mechanical_name):
    evidence = Path('validation/evidence/reference-model')
    receipt = evidence/(case+'.json'); run = json.loads(receipt.read_text())
    mechanical_path = evidence/(mechanical_name+'.json')
    mechanical = json.loads(mechanical_path.read_text())
    assert mechanical['passed'] and mechanical['case'] == case
    p = run['parameters']; m = p['material']
    assert run['exit_code'] == 0 and p['material_interface'] == 'one_solid_s_g_w'
    assert not p['matched'] and p['condense_solid_velocity'] and not p['freeze']
    exodus = Path('build/reference-model')/(case+'.e')
    assert mechanical['bindings'][str(exodus)] == hashlib.sha256(exodus.read_bytes()).hexdigest()
    phases = ['g','w'] if p['gas'] else ['w']
    indices = dict(g=0,w=1)
    with Dataset(exodus) as f:
        conn = np.asarray(f['connect1'][:],dtype=int)-1
        X = np.asarray(np.column_stack([f['coordx'][:],f['coordy'][:]]))[conn]
        names = list(chartostring(f['name_nod_var'][:]))
        en = list(chartostring(f['name_elem_var'][:]))
        gn = list(chartostring(f['name_glo_var'][:]))
        nod = {n:np.asarray(f[f'vals_nod_var{names.index(n)+1}'][:])[:,conn]
               for n in ['ux','uy','d','pw','sg']+['v'+a+b for a in phases for b in ['x','y']]}
        cell = {n:np.asarray(f[f'vals_elem_var{en.index(n)+1}eb1'][:]) for n in en}
        global_values = np.asarray(f['vals_glo_var'][:])
        glob = {n:global_values[:,i] for i,n in enumerate(gn)}
        times = np.asarray(f['time_whole'][:])
    assert len(mechanical['records']) == len(times)-1
    assert np.max(abs(np.array([r['time'] for r in mechanical['records']])-times[1:])) < 1e-12
    layout = rectangular_layout(X); count = len(conn); grid = layout['grid']
    reference_volume = float(layout['areas'].sum())
    data = Data(G=np.array([m['G'],0.]),K=np.array([m['K'],0.]),Ks=np.array([m['K_s'],1.]),
        phi0=np.array([m['reference_solid_fraction'],0.]),
        rho0=np.array([m['reference_density'][0],1.,*m['reference_density'][1:]]),
        fluid_bulk=np.array([p.get('gas_bulk',1.),p['water_bulk']]),Gc=np.array([m['toughness'],0.]),
        ell=np.array([m['length'],1.]),shape=np.array([m['degradation_shape'],1.01]),
        capillary_offset=p.get('capillary_offset',0.),capillary_curvature=p['capillary_curvature'])
    displacement = np.stack([nod['ux'],nod['uy']],axis=-1)
    velocity = {a:np.stack([nod['v'+a+'x'],nod['v'+a+'y']],axis=-1) for a in phases}
    solid_velocity = np.zeros_like(displacement)
    solid_velocity[1:] = np.diff(displacement,axis=0)/np.diff(times)[:,None,None,None]
    nodes,weights = np.polynomial.legendre.leggauss({'FIFTH':3,'SEVENTH':4,'NINTH':5}[p.get('quadrature_order','FIFTH')])
    quadrature = [(x,y,wx*wy) for x,wx in zip(nodes,weights) for y,wy in zip(nodes,weights)]

    def chemical(pressure,index):
        K = data.fluid_bulk[index]; rho0 = data.rho0[index+2]
        if K == 0:
            return pressure/rho0
        assert np.all(1+pressure/K > 0)
        return K/rho0*np.log1p(pressure/K)

    def state(k,e,xi,eta):
        N,G,P,B,reference_det = reference_shapes(X[e],xi,eta)
        F = np.eye(3); F[:2,:2] += displacement[k,e].T@G
        J = np.linalg.det(F); inverse = np.linalg.inv(F)
        damage = P@nod['d'][k,e,:4]
        pressure = P@nod['pw'][k,e,:4]+cell['pressure_cell'][k,e]
        saturation = P@nod['sg'][k,e,:4]+cell.get('saturation_cell',np.zeros_like(cell['pressure_cell']))[k,e]
        physical = evaluate(F,damage,np.r_[B.T@nod['d'][k,e,:4],0.],pressure,saturation,data)
        assert J > 0 and min(physical['fractions'][indices[a]] for a in phases) > 0
        g = -m['degradation_shape']*np.expm1(np.log((m['degradation_shape']-1)/m['degradation_shape'])*(1-damage)**2)
        metric = inverse.T@np.diag([1.,1.,0.])@inverse/(layout['hmin'][e]**2)
        H = np.trace(metric)*np.eye(3)+metric/3
        result = dict(energy=physical['energy'],N=N,P=P,B=B,reference_det=reference_det,
                      gradS=np.r_[B.T@nod['sg'][k,e,:4],0.])
        for a in phases:
            i = indices[a]; phase_pressure = physical['pg' if a == 'g' else 'pw']
            ratio = 1+phase_pressure/data.fluid_bulk[i] if data.fluid_bulk[i] else 1.
            rho = data.rho0[i+2]*ratio; assert rho > 0
            phi = physical['fractions'][i]
            relative = np.r_[N@(velocity[a][k,e]-solid_velocity[k,e]),0.]
            viscosity = m['gas_viscosity' if a == 'g' else 'water_viscosity']
            sf = saturation if a == 'g' else 1-saturation
            D = np.eye(3)*(viscosity*g/(m['permeability']*(sf*sf+1e-4)))+H*(viscosity*(1-g)/phi)
            result[a] = dict(mass=physical['masses'][i],mu=chemical(phase_pressure,i),
                pressure=phase_pressure,rho=rho,W=J*rho*inverse@(phi*relative),
                mobility=J*rho*inverse@np.linalg.solve(D,inverse.T))
        return result

    records = []; maximum_energy_average_defect = 0.
    for k in range(1,len(times)):
        dt = times[k]-times[k-1]
        tests = {}
        for a in phases:
            pressure_nodes = nod['pw'][k,:,:4].copy()
            if a == 'g':
                pressure_nodes += p['capillary_curvature']*nod['sg'][k,:,:4]
            tests[a] = chemical(pressure_nodes,indices[a])
        # Orthogonal constant correction: preserve the cell-average exact mu.
        increments = {a:np.zeros(count) for a in phases}
        cache = {}
        energy_now = energy_old = 0.
        for e in range(count):
            for xi,eta,natural_weight in quadrature:
                current = state(k,e,xi,eta); old = state(k-1,e,xi,eta)
                w = natural_weight*current['reference_det']
                cache[e,xi,eta] = current,old
                energy_now += w*current['energy']; energy_old += w*old['energy']
                for a in phases:
                    increments[a][e] += w*(current[a]['mu']-current['P']@tests[a][e])/layout['areas'][e]
        maximum_energy_average_defect = max(maximum_energy_average_defect,
            abs(energy_now/reference_volume-glob['energy'][k]),abs(energy_old/reference_volume-glob['energy'][k-1]))
        mass_test = transport = exact_mass_work = projection = source = exact_source = ev_volume = gauge = 0.
        start = p.get('source_start_time',p['dt'])
        source_active = times[k] > start+1e-10
        radius = p.get('well_half_width',0.)
        for e in range(count):
            for xi,eta,natural_weight in quadrature:
                current,old = cache[e,xi,eta]
                w = natural_weight*current['reference_det']
                P = current['P']; B = current['B']
                source_density = 0.
                if radius and source_active:
                    position = P@X[e,:4]; z = (position-3)/radius
                    if np.max(abs(z)) < 1:
                        source_density = 225/(256*radius**2)*np.prod((1-z*z)**2)
                for a in phases:
                    test = P@tests[a][e]+increments[a][e]
                    gradient = np.r_[B.T@tests[a][e],0.]
                    rate = (current[a]['mass']-old[a]['mass'])/dt
                    mass_test += w*test*rate
                    exact_mass_work += w*current[a]['mu']*rate
                    projection += w*(current[a]['mu']-test)*rate
                    transport += w*np.dot(current[a]['W'],gradient)
                    share = p['gas_source_fraction'] if a == 'g' else 1-p['gas_source_fraction']
                    source += w*source_density*p['rate']*share*test
                    exact_source += w*source_density*p['rate']*share*current[a]['mu']
                    multiplier = glob['saturation_gauge'][k] if a == 'g' else glob['pressure_gauge'][k]-(glob['saturation_gauge'][k] if 'saturation_gauge' in glob else 0.)
                    gauge += w*increments[a][e]*multiplier
                    if a == 'g':
                        ev_volume += w*current[a]['rho']*cell['entropy_viscosity'][k-1,e]*np.dot(current['gradS'],gradient)
        if not radius and source_active:
            containing = [e for e in range(count) if np.all(X[e].min(axis=0) <= 3+1e-11) and np.all(X[e].max(axis=0) >= 3-1e-11)]
            assert p['point_trace'] == 'arithmetic'
            for e in containing:
                spacing = np.array([layout['widths'][e],layout['heights'][e]])
                xi,eta = 2*(np.array([3.,3.])-X[e,0])/spacing-1
                P = reference_shapes(X[e],xi,eta)[2]
                point_state = state(k,e,xi,eta)
                for a in phases:
                    share = p['gas_source_fraction'] if a == 'g' else 1-p['gas_source_fraction']
                    source += p['rate']*share*(P@tests[a][e]+increments[a][e])/len(containing)
                    exact_source += p['rate']*share*point_state[a]['mu']/len(containing)
        physical_face = penalty_face = ev_flux = ev_adjoint = 0.
        for (i,j),left in grid.items():
            for axis,key in [(0,(i+1,j)),(1,(i,j+1))]:
                if key not in grid:
                    continue
                right = grid[key]; normal = np.eye(3)[axis]
                h = min(layout['hmin'][left],layout['hmin'][right])
                edge_length = layout['heights'][left] if axis == 0 else layout['widths'][left]
                for z,w0 in zip(nodes,weights):
                    l = state(k,left,1,z) if axis == 0 else state(k,left,z,1)
                    r = state(k,right,-1,z) if axis == 0 else state(k,right,z,-1)
                    w = edge_length*w0/2
                    for a in phases:
                        jump = increments[a][left]-increments[a][right]
                        physical_face += w*jump*np.dot((l[a]['W']+r[a]['W'])/2,normal)
                        mobility = .5*(normal@l[a]['mobility']@normal+normal@r[a]['mobility']@normal)
                        penalty_face += w*jump*4/h*mobility*(l[a]['pressure']-r[a]['pressure'])
                        if a == 'g':
                            A = l[a]['rho']*cell['entropy_viscosity'][k-1,left]
                            C = r[a]['rho']*cell['entropy_viscosity'][k-1,right]
                            dS = cell['saturation_cell'][k,left]-cell['saturation_cell'][k,right]
                            ev_flux += w*jump*(-.5*np.dot(A*l['gradS']+C*r['gradS'],normal)+4/h*.5*(A+C)*dS)
                            gl = np.r_[l['B'].T@tests[a][left],0.]
                            gr = np.r_[r['B'].T@tests[a][right],0.]
                            ev_adjoint -= w*.5*np.dot(A*gl+C*gr,normal)*dS
        mass_residual = mass_test-transport+physical_face+penalty_face+ev_volume+ev_flux+ev_adjoint+gauge-source
        mass_scale = max(abs(mass_test),abs(transport),abs(source),abs(physical_face),abs(penalty_face),abs(ev_volume)+abs(ev_flux)+abs(ev_adjoint),1e-20)
        work = mechanical['records'][k-1]
        essential_work = work.get('essential_test_work',0.)
        if essential_work:
            assert mechanical.get('essential_work_accounted') and mechanical.get('homogeneous_test_constructed')
            assert mechanical.get('exact_zero_phase_boundary_verified')
        material = work['material_pressure_potential_direction_power']
        dissipation = work['damage_dissipation']+work['darcy_heating']+work['intrinsic_shear_heating']
        pressure_work = work['pressure_volume_work']+work['centered_pressure_fraction_face_work']
        energy_rate = (energy_now-energy_old)/dt
        temporal = energy_rate-material-exact_mass_work
        spatial = transport-pressure_work
        source_projection = exact_source-source
        balance = energy_rate+dissipation-exact_source+physical_face+penalty_face+ev_volume+ev_flux+ev_adjoint+gauge-essential_work
        mechanical_residual = material+dissipation+pressure_work-essential_work
        reconstructed = temporal+projection+spatial+mechanical_residual+mass_residual-source_projection
        records.append(dict(time=float(times[k]),energy_rate=energy_rate,physical_dissipation=dissipation,
            chemical_source_power=exact_source,EG_test_source_power=source,
            source_projection_work=source_projection,physical_mass_facet_work=physical_face,
            pressure_penalty_chemical_work=penalty_face,entropy_volume_work=ev_volume,
            entropy_flux_work=ev_flux,entropy_adjoint_work=ev_adjoint,gauge_work=gauge,
            combined_temporal_chain_remainder=temporal,chemical_EG_projection_work=projection,
            pressure_transport_discrepancy=spatial,mechanical_weak_residual=mechanical_residual,
            essential_test_work=essential_work,
            chemical_mass_weak_residual=mass_residual,relative_chemical_mass_residual=abs(mass_residual)/mass_scale,
            energy_balance_before_remainders=balance,energy_balance_reconstruction_defect=balance-reconstructed,
            passed=bool(abs(mass_residual)/mass_scale < 2e-6)))
    assert maximum_energy_average_defect < 1e-11
    paths = [Path(__file__),receipt,mechanical_path,exodus,Path(__file__).with_name('model.py'),
             Path(__file__).with_name('transverse_mesh.py'),Path(__file__).parent/'wilson_landis/circular_mesh.py']
    return dict(scope=__doc__,passed=all(r['passed'] for r in records),case=case,records=records,
        relative_chemical_mass_gate=2e-6,maximum_compiled_energy_average_defect=maximum_energy_average_defect,
        reference_geometry='actual_affine_QUAD9_rectangles',
        chemical_test='continuous nodal EOS potential of CG pressure/saturation plus element mean correction to exact potential',
        temporal_remainder='combined stored-energy and mass endpoint chain remainder; not discarded',
        boundary_mass_flux='zero: fixed displacement and no-slip phase velocities on all exterior sides',
        energy_stability_or_propagation_established=False,opening_resolution_item9='outstanding',
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--mechanical',required=True)
    parser.add_argument('--name',required=True); args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    result = audit(args.case,args.mechanical)
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output,result['passed'],max(r['relative_chemical_mass_residual'] for r in result['records']))
    assert result['passed'], 'Preserve failed energy/mass-work evidence.'


if __name__ == '__main__':
    main()
