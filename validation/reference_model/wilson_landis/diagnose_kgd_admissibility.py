"""Reconstruct finite mineral volumes at accepted KGD volume/face points.

The principal Lambert W root is checked against the scalar Brent reference
and compiled cell inventories. Corners are sampled separately from assembly
quadrature; this diagnostic does not certify positivity between samples.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
from netCDF4 import Dataset, chartostring
from scipy.special import lambertw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data, evaluate
from integration_rule import rule
from verify_fracture_transport import shapes


def diagnose(name, samples=4, all_states=False, execution_receipt=None, evidence_name=None):
    file = (Path(execution_receipt) if execution_receipt else
            Path('validation/evidence/reference-model')/(name+'.json'))
    receipt = json.loads(file.read_text())
    if execution_receipt:
        witness = receipt['interrupted_prefix_witness']
        assert receipt['case'] == name and receipt['exit_code'] is None
        assert witness['matching_simulation_absent'] and all(witness['original_handles_missing'].values())
        for source, expected in witness['sha256'].items():
            assert hashlib.sha256(Path(source).read_bytes()).hexdigest() == expected, source
    p = receipt['parameters']
    exodus = Path('build/reference-model/wilson-landis')/(name+'.e')
    with Dataset(exodus) as mesh:
        nn = list(chartostring(mesh['name_nod_var'][:]))
        en = list(chartostring(mesh['name_elem_var'][:]))
        times = np.asarray(mesh['time_whole'][:])
        selected = np.unique(np.r_[np.linspace(0, len(times)-1, samples).astype(int),
                                   np.arange(max(0, len(times)-3), len(times))])
        if all_states:
            selected = np.arange(len(times))
        conn = np.asarray(mesh['connect1'][:])-1
        xy = np.array([mesh['coordx'][:], mesh['coordy'][:]]).T[conn]
        nod = {n: np.asarray(mesh[f'vals_nod_var{nn.index(n)+1}'][selected])[:, conn] for n in ('ux', 'uy', 'd', 'pw')}
        pc = np.asarray(mesh[f'vals_elem_var{en.index("pressure_cell")+1}eb1'][selected])
        compiled = np.asarray(mesh[f'vals_elem_var{en.index("water_mass_cell")+1}eb1'][selected])
        ids = np.asarray(mesh['elem_num_map'][:])-1
    widths = xy[:, :4].max(axis=1)-xy[:, :4].min(axis=1)
    phi0 = p['reference_solid_fraction']
    data = Data(G=np.array([p['G'], 0.]), K=np.array([p['K'], 0.]),
                Ks=np.array([p['K_s'], 1.]), phi0=np.array([phi0, 0.]),
                rho0=np.ones(4), fluid_bulk=np.array([0., p.get('water_bulk', 0.)]),
                Gc=np.array([p['Gc']/phi0, 0.]), ell=np.array([p['ell_s'], p['ell_s']]),
                shape=np.array([1.01, 1.01]), capillary_offset=0, capillary_curvature=0)
    nodes, weights = rule(p.get('quadrature_order','FIFTH'),p.get('quadrature_type','GAUSS'))
    gauss_points = len(nodes)
    assert p.get('quadrature_points_per_axis', gauss_points) == gauss_points
    points = [(x, y, 'volume', wx*wy/4) for x, wx in zip(nodes, weights) for y, wy in zip(nodes, weights)]
    points += [(x, y, 'facet', 0.) for x in (-1., 1.) for y in nodes]
    points += [(x, y, 'facet', 0.) for y in (-1., 1.) for x in nodes]
    points += [(x, y, 'corner', 0.) for x in (-1., 1.) for y in (-1., 1.)]
    history, reference_defect, compiled_defect = [], 0., 0.
    for saved, frame in enumerate(selected):
        u = np.stack([nod['ux'][saved], nod['uy'][saved]], axis=-1)
        minimum, minimum_J = {}, dict(volume=np.inf, facet=np.inf, corner=np.inf)
        inventory = np.zeros(len(conn))
        maximum_root_residual = 0.
        for x, y, entity, weight in points:
            _, raw_g2, q1, raw_g1 = shapes(x, y, 2.)
            g2 = raw_g2[None]*2/widths[:, None, :]
            g1 = raw_g1[None]*2/widths[:, None, :]
            F = np.eye(2)[None]+np.einsum('eai,eaj->eij', u, g2)
            J = np.linalg.det(F)
            assert np.min(J) > 0, (entity, float(np.min(J)))
            gradient = np.einsum('eai,ea->ei', g1, nod['d'][saved, :, :4])
            spatial = np.einsum('eji,ej->ei', np.linalg.inv(F), gradient)
            d = nod['d'][saved, :, :4]@q1
            pressure = nod['pw'][saved, :, :4]@q1+pc[saved]
            h = p['Gc']/phi0/2*(d*d/p['ell_s']+p['ell_s']*np.sum(spatial*spatial, axis=1))
            chi = d*d*(3-2*d)
            c = (phi0-p['K']/p['K_s'])/p['K_s']*(1-chi)
            target = p['K']/p['K_s']*(1-chi)*np.log(J)
            W = lambertw(c*(pressure+h)/phi0*np.exp(target/phi0))
            assert np.max(abs(W.imag)) < 1e-13
            r = np.exp(target/phi0-W.real)
            branch_tangent = phi0+c*(pressure+h)*r
            assert np.min(branch_tangent) > 0
            defect = abs(phi0*np.log(r)+c*(pressure+h)*r-target)
            maximum_root_residual = max(maximum_root_residual, float(np.max(defect)))
            pore = 1-phi0*r/J
            density = 1+pressure/p['water_bulk'] if p.get('water_bulk', 0.) else np.ones_like(pressure)
            inventory += weight*J*pore*density
            minimum_J[entity] = min(minimum_J[entity], float(np.min(J)))
            e = int(np.argmin(pore))
            if entity not in minimum or pore[e] < minimum[entity]['pore_fraction']:
                minimum[entity] = dict(pore_fraction=float(pore[e]), J=float(J[e]),
                    damage=float(d[e]), pressure=float(pressure[e]), mineral_volume=float(r[e]),
                    element_global_id=int(ids[e]), reference_position=(q1@xy[e, :4]).tolist(),
                    element_reference_point=[float(x), float(y)], F=F[e].tolist())
            # Compare selected states with the independent scalar Brent root.
            for e in sorted({0, len(conn)//2, int(np.argmin(pore))}):
                tensor = np.eye(3)
                tensor[:2, :2] = F[e]
                physical = evaluate(tensor, d[e], np.r_[gradient[e], 0.], pressure[e], 0., data)
                reference_defect = max(reference_defect, float(abs(physical['volumes'][0]-r[e])))
        compiled_defect = max(compiled_defect, float(np.max(abs(inventory-compiled[saved]))))
        history.append(dict(time=float(times[frame]), frame=int(frame), minimum_J_by_entity=minimum_J,
                            minimum_pore_by_entity=minimum, maximum_mineral_root_residual=maximum_root_residual))
    result = dict(scope='Selected accepted KGD states, independent finite mineral reconstruction at volume/face Gauss points and separately sampled corners',
        case=name, execution_exit_code=receipt['exit_code'], final_time=float(times[-1]),
        quadrature_points_per_axis=gauss_points, quadrature_type=p.get('quadrature_type','GAUSS'),
        all_accepted_states_included=all_states,
        requested_end_time=p['end'], history=history,
        maximum_compiled_cell_mass_defect=compiled_defect, maximum_Brent_root_difference=reference_defect,
        branch='Principal Lambert W with positive pressure-connected mineral tangent',
        limitation=('All saved accepted times included; points between quadrature/corner samples are not certified.' if all_states else
                    'Corners are not assembly quadrature. Unsampled times and points between samples are not certified.'),
        sha256={str(f): hashlib.sha256(f.read_bytes()).hexdigest() for f in
                (file, exodus, Path(__file__), Path(__file__).resolve().parents[1]/'model.py',
                 Path(__file__).resolve().parents[1]/'verify_fracture_transport.py',
                 Path(__file__).resolve().parents[1]/'integration_rule.py')})
    assert compiled_defect < 2e-10 and reference_defect < 2e-12
    suffix = '-admissibility-all-states.json' if all_states else '-admissibility.json'
    target = Path('validation/evidence/reference-model', (evidence_name or name)+suffix)
    if evidence_name:
        assert not target.exists()
    target.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('case')
    parser.add_argument('--samples', type=int, default=4)
    parser.add_argument('--all-states', action='store_true')
    parser.add_argument('--evidence-name', help='Write a distinct audit artifact without replacing an existing controller output.')
    parser.add_argument('--execution-receipt', help='Explicit recovered interrupted-prefix witness; never a successful execution.')
    args = parser.parse_args()
    diagnose(args.case, args.samples, args.all_states, args.execution_receipt, args.evidence_name)
