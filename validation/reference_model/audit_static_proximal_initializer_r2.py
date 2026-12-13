"""Independently audit numerical proximal steps before original static polish.

The original finite energy/force assembly is retained from the qualified
snapshot reader. Explicit reference Q2 displacement and Q1 damage mass increments
are added to their respective tests. No proximal state qualifies the physical preparation.
"""
from pathlib import Path
import argparse,json,os,sys
import numpy as np
from netCDF4 import Dataset,chartostring
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from model import Data
from circular_kgd_fields import basis
from damaged_grain_field_reference import mineral,directional
from verify_traction_free_preparation_equilibrium_r2 import energy
from verify_kgd_bracket_prefix import checked,sha

def assemble(points, conn, u, d, material, beta, damage_increment, pseudo_dt, displacement_increment=None, displacement_coefficient=0.):
    m = material
    data = Data(G=np.array([m['G'], 0.]), K=np.array([m['K'], 0.]),
        Ks=np.array([m['K_s'], 1.]), phi0=np.array([m['reference_solid_fraction'], 0.]),
        rho0=np.array([m['reference_density'][0], 1., *m['reference_density'][1:]]),
        fluid_bulk=np.array([m['gas_bulk'], m['water_bulk']]),
        Gc=np.array([m['toughness'], 0.]), ell=np.array([m['length'], 1.]),
        shape=np.array([m['degradation_shape'], 1.01]),
        capillary_offset=m['capillary_offset'], capillary_curvature=m['capillary_curvature'])
    assert data.capillary_offset == data.capillary_curvature == 0
    X, U, D = points[conn], u[conn], d[conn[:, :4]]
    count = len(conn)
    Ru = np.zeros((len(points), 2))
    local, gradient_residual = np.zeros(len(points)), np.zeros(len(points))
    total_energy = 0.
    proximal = np.zeros(len(points))
    proximal_penalty = 0.
    proximal_u = np.zeros_like(Ru)
    displacement_penalty = 0.
    q, w = np.polynomial.legendre.leggauss(4)

    def state(xi, eta):
        N, G, P, B = [v[0] for v in basis(xi, eta)]
        jac = np.einsum('eni,nj->eij', X, G)
        det = np.linalg.det(jac)
        assert np.all(det > 0)
        inverse = np.linalg.inv(jac)
        Gx, Bx = G @ inverse, B @ inverse
        F = np.broadcast_to(np.eye(3), (count, 3, 3)).copy()
        F[:, :2, :2] += np.einsum('eni,enj->eij', U, Gx)
        damage = D @ P
        gradient = np.zeros((count, 3))
        gradient[:, :2] = np.einsum('en,enj->ej', D, Bx)
        return F, damage, gradient, det, Gx, Bx, P, N

    zero = np.zeros(count)
    zero_F = np.zeros((count, 3, 3))
    zero_g = np.zeros((count, 3))
    for xi, wx in zip(q, w):
        for eta, wy in zip(q, w):
            F, damage, gradient, det, Gx, Bx, P, N = state(xi, eta)
            dv = wx * wy * det
            if displacement_coefficient:
                assert displacement_increment is not None and displacement_increment.shape == u.shape
                du = np.einsum('eni,n->ei',displacement_increment[conn],N)
                displacement_penalty += displacement_coefficient*float(dv @ np.sum(du*du,axis=1))/(2*pseudo_dt)
                for node in range(9):
                    for component in range(2):
                        np.add.at(proximal_u[:,component],conn[:,node],dv*displacement_coefficient*du[:,component]*N[node]/pseudo_dt)
            increment = damage_increment[conn[:, :4]] @ P
            proximal_penalty += float(dv @ (increment * increment)) / (2 * pseudo_dt)
            for node in range(4):
                np.add.at(proximal, conn[:, node], dv * increment * P[node] / pseudo_dt)
            for node in range(9):
                for component in range(2):
                    delta = np.zeros_like(F)
                    delta[:, component, :2] = Gx[:, node]
                    value = dv * directional(F, damage, gradient, zero, data, delta, zero, zero_g, beta)
                    np.add.at(Ru[:, component], conn[:, node], value)
            for node in range(4):
                value = dv * directional(F, damage, gradient, zero, data, zero_F,
                                         np.full(count, P[node]), zero_g, beta)
                np.add.at(local, conn[:, node], value)
                delta = np.zeros_like(gradient)
                delta[:, :2] = Bx[:, node]
                value = dv * directional(F, damage, gradient, zero, data, zero_F, zero, delta, beta)
                np.add.at(gradient_residual, conn[:, node], value)
            total_energy += float(dv @ energy(F, damage, gradient, zero, zero, data, beta))
    origin = np.all(abs(points - [0., 0.]) < 1e-10, axis=1)
    rotation = np.all(abs(points - [6., 0.]) < 1e-10, axis=1)
    assert origin.sum() == rotation.sum() == 1
    fixed = np.zeros_like(Ru, dtype=bool)
    fixed[origin, :] = True
    fixed[rotation, 1] = True
    vertices = np.unique(conn[:, :4])
    damage = d[vertices]
    seed = ((abs(points[vertices, 1] - 3) < 1e-10) &
            (points[vertices, 0] >= 2 - 1e-10) & (points[vertices, 0] <= 4 + 1e-10))
    assert seed.any()
    lower, upper = damage < 1e-8, damage > 1 - 1e-8

    def kkt(residual):
        r = residual[vertices]
        value = abs(r)
        value[lower] = np.maximum(-r[lower], 0.)
        value[upper] = np.maximum(r[upper], 0.)
        value[seed] = 0.
        return float(value.max()) / (m['reference_solid_fraction'] * m['toughness'])

    domains = {}
    locations = dict(volume=[(a, b) for a in q for b in q],
        facet=[(a, b) for z in q for a, b in [(z, -1), (1, z), (z, 1), (-1, z)]],
        corner=[(-1, -1), (1, -1), (1, 1), (-1, 1)])
    for entity, locations_ in locations.items():
        min_J, min_pore = float('inf'), float('inf')
        for xi, eta in locations_:
            F, damage_, gradient, *_ = state(xi, eta)
            result = mineral(F, damage_, gradient, zero, data, beta)
            min_J = min(min_J, float(np.min(result['J'])))
            min_pore = min(min_pore, float(np.min(result['J'] - data.phi0[0] * result['r'])))
        domains[entity] = dict(minimum_J=min_J, minimum_reference_pore_volume=min_pore,
                               passed=min_J > 0 and min_pore > 0)
    original_force = float(np.max(abs(Ru[~fixed]))) / m['G']
    Ru += proximal_u
    force = float(np.max(abs(Ru[~fixed]))) / m['G']
    original_damage_defect = kkt(local + gradient_residual)
    damage_defect = kkt(local + gradient_residual + proximal)
    bound = 32 * np.finfo(float).eps
    return dict(free_displacement_residual_divided_by_G=force,
        original_free_displacement_residual_divided_by_G=original_force,
        damage_KKT_divided_by_reference_effective_Gc=damage_defect,
        original_damage_KKT_divided_by_reference_effective_Gc=original_damage_defect,
        proximal_penalty=proximal_penalty+displacement_penalty,
        damage_proximal_penalty=proximal_penalty,displacement_proximal_penalty=displacement_penalty,
        energy=total_energy, omission_controls=dict(without_gradient=kkt(local), without_local=kkt(gradient_residual)),
        damage_bounds_passed=bool(damage.min() >= -bound and damage.max() <= 1 + bound),
        fixed_seed_error=float(np.max(abs(damage[seed] - 1))),
        maximum_pin_displacement_error=max(float(abs(u[origin]).max()), float(abs(u[rotation, 1]).max())),
        sampled_domain=domains, force_gate=1e-10, damage_KKT_gate=1e-4,
        force_gate_passed=force < 1e-10, damage_KKT_gate_passed=damage_defect < 1e-4)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--name',required=True)
    parser.add_argument('--cpu',type=int,required=True)
    parser.add_argument('--invariant-reference');parser.add_argument('--invariant-qualification')
    args=parser.parse_args();os.sched_setaffinity(0,{args.cpu})
    E=Path('validation/evidence/reference-model');output=E/(args.name+'.json');assert not output.exists()
    receipt=E/(args.case+'.json');run=checked(receipt);p=run['parameters']
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    assert p['stage']=='static_proximal_initializer' and p['numerical_proximal_coefficient']==1
    assert not p['physical_time_advanced'] and not p['physical_damage_viscosity_changed']
    field=Path('build/reference-model')/(args.case+'.e');assert sha(field)==run['bindings'][str(field)]
    def read(path):
        with Dataset(path) as f:
            points=np.column_stack([f['coordx'][:],f['coordy'][:]])
            conn=np.asarray(f['connect1'][:],int)-1
            names=list(chartostring(f['name_nod_var'][:]))
            values={n:np.asarray(f['vals_nod_var'+str(names.index(n)+1)][:]) for n in ['ux','uy','d','pw','sg']}
            return points,conn,values,np.asarray(f['time_whole'][:])
    points,conn,values,times=read(field)
    assert len(times)==p['numerical_pseudo_steps']+1
    np.testing.assert_allclose(times,np.arange(len(times))*p['numerical_pseudo_dt'],rtol=0,atol=1e-14)
    assert np.max(abs(values['pw']))==np.max(abs(values['sg']))==0
    rows=[];paths=[Path(__file__),receipt,field,Path('validation/reference_model/evaluate_preparation_snapshot_r1.py'),Path('validation/reference_model/damaged_grain_field_reference.py'),Path('validation/reference_model/verify_traction_free_preparation_equilibrium_r2.py')]
    control=E/'moving-water-static-snapshot-reader-control-r1.json';assert checked(control)['original_equilibrium_control_exact'];paths.append(control)
    for k in range(len(times)):
        increment=np.zeros(len(points)) if k==0 else values['d'][k]-values['d'][k-1]
        du=np.zeros((len(points),2)) if k==0 else np.column_stack([values['ux'][k]-values['ux'][k-1],values['uy'][k]-values['uy'][k-1]])
        result=assemble(points,conn,np.column_stack([values['ux'][k],values['uy'][k]]),values['d'][k],p['material'],p['beta_s'],increment,p['numerical_pseudo_dt'],du,p.get('numerical_displacement_proximal_coefficient',0.))
        compiled=[float(r['energy']) for r in run['history'] if abs(float(r['time'])-times[k])<1e-12]
        assert len(compiled)==1
        energy_error=abs(result['energy']/compiled[0]-1)
        gates=dict(energy_reader=energy_error<1e-10,bounds=result['damage_bounds_passed'],seed=result['fixed_seed_error']==0,rigid_pins=result['maximum_pin_displacement_error']<1e-12,domain=all(row['passed'] for row in result['sampled_domain'].values()))
        if k:
            gates.update(force=result['force_gate_passed'],proximal_damage=result['damage_KKT_gate_passed'],energy_descent=result['energy']+result['proximal_penalty']<=rows[-1]['independent_state']['energy']+1e-12)
        rows.append(dict(numerical_step=k,numerical_time=float(times[k]),independent_state=result,compiled_energy=compiled[0],relative_energy_error=energy_error,gates=gates,passed=all(gates.values())))
        print('step',k,'gates',gates,'original damage',result['original_damage_KKT_divided_by_reference_effective_Gc'],flush=True)
    invariant=None
    if args.invariant_reference:
        assert args.invariant_qualification
        proof=E/(args.invariant_qualification+'.json');assert checked(proof)['passed']
        rp=E/(args.invariant_reference+'.json');reference=checked(rp);assert reference['parameters']['material']==p['material']
        rf=Path('build/reference-model')/(args.invariant_reference+'.e');assert sha(rf)==reference['bindings'][str(rf)]
        xp,xc,xv,xt=read(rf);np.testing.assert_array_equal(xp,points);np.testing.assert_array_equal(xc,conn)
        independent={'ux':np.arange(len(points)),'uy':np.arange(len(points)),'d':np.unique(conn[:,:4])}
        errors={n:float(np.max(abs(values[n][:,ids]-xv[n][-1,ids]))) for n,ids in independent.items()}
        gate=5e-10
        invariant=dict(maximum_independent_field_change=errors,absolute_gate=gate,passed=max(errors.values())<gate and rows[-1]['independent_state']['original_damage_KKT_divided_by_reference_effective_Gc']<1e-4 and rows[-1]['independent_state']['original_free_displacement_residual_divided_by_G']<1e-10)
        paths += [proof,rp,rf]
    passed=all(row['passed'] for row in rows) and (invariant is None or invariant['passed'])
    output.write_text(json.dumps(dict(scope=__doc__,case=args.case,passed=passed,steps=rows,invariant_equilibrium=invariant,numerical_term_must_be_removed_before_static_qualification=True,physical_initialization_qualified=False,physical_opening_gate9_qualified=False,bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(output,passed,flush=True);assert passed

if __name__=='__main__':main()
