"""Resolve local pore-closure margins in preserved intrinsic fracture fields.

Uses eq:ct-mineral-pressure-residual and fixed reference solid mass. The
parameter substitutions below are local diagnostics, not alternative solutions.
No phase fraction is clipped and no physical threshold is inferred from a run.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from netCDF4 import Dataset, chartostring

from model import mineral_volume
from verify_fracture_transport import shapes


def local_state(J, damage, h, pressure, material):
    phi0 = material['reference_solid_fraction']
    fraction = 1-damage*damage*(3-2*damage)
    x = material['K']/material['K_s']*fraction
    c = (phi0-material['K']/material['K_s'])/material['K_s']*fraction
    r = mineral_volume(phi0, c*(pressure+h), x*np.log(J))
    return dict(J=float(J), damage=float(damage), mineral_volume=float(r),
                pore_fraction=float(1-phi0*r/J),
                reference_pore_volume=float(J-phi0*r),
                closure_volume_margin=float(J-phi0*r))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cases', nargs='+')
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence/(args.name+'.json')
    assert not output.exists()
    records = []
    bindings = [Path(__file__), Path(__file__).with_name('model.py'),
                Path(__file__).with_name('verify_fracture_transport.py')]
    controls = []
    for case in args.cases:
        receipt_path = evidence/(case+'.json')
        diagnostic_path = evidence/(case+'-admissibility.json')
        receipt = json.loads(receipt_path.read_text())
        diagnostic = json.loads(diagnostic_path.read_text())
        p = receipt['parameters']; m = p['material']
        assert p['material_interface'] == 'one_solid_s_g_w' and not p['matched']
        invalid = [r for r in diagnostic['history']
                   if min(r['minimum_pore_by_entity'].values()) <= 0]
        assert invalid, 'This diagnostic requires a preserved inadmissible history.'
        chosen = {invalid[0]['time']: invalid[0], invalid[-1]['time']: invalid[-1]}
        exodus = Path('build/reference-model')/(case+'.e')
        assert hashlib.sha256(exodus.read_bytes()).hexdigest() == diagnostic['exodus_sha256']
        with Dataset(exodus) as mesh:
            names = list(chartostring(mesh['name_nod_var'][:]))
            element_names = list(chartostring(mesh['name_elem_var'][:]))
            conn = np.asarray(mesh['connect1'][:])-1
            ids = np.asarray(mesh['elem_num_map'][:])-1
            points = np.column_stack([mesh['coordx'][:], mesh['coordy'][:]])
            times = np.asarray(mesh['time_whole'][:])
            for time, witness in sorted(chosen.items()):
                saved = int(np.argmin(abs(times-time)))
                assert abs(times[saved]-time) < 1e-12
                worst = witness['minimum_pore_state']
                element = int(np.flatnonzero(ids == worst['element_global_id'])[0])
                nodes = conn[element]; xy = points[nodes]
                hcell = 6/p['cells']
                natural = 2*(np.asarray(worst['reference_position'])-xy.min(axis=0))/hcell-1
                _, g2, q1, g1 = shapes(*natural, hcell)

                def nodal(name, step):
                    return np.asarray(mesh[f'vals_nod_var{names.index(name)+1}'][step,nodes])

                def cell(name):
                    if name not in element_names:
                        return 0.
                    return float(mesh[f'vals_elem_var{element_names.index(name)+1}eb1'][saved,element])

                def deformation(step):
                    F = np.eye(3)
                    F[:2,:2] += np.column_stack([nodal('ux',step),nodal('uy',step)]).T@g2
                    return F

                F = deformation(saved); J = float(np.linalg.det(F))
                damage = float(q1@nodal('d',saved)[:4])
                gradient = np.r_[g1.T@nodal('d',saved)[:4],0.]
                spatial = np.linalg.solve(F.T,gradient)
                hs = m['toughness']/2*(damage**2/m['length']+m['length']*(spatial@spatial))
                pressure = float(q1@nodal('pw',saved)[:4]+cell('pressure_cell'))
                saturation = float(q1@nodal('sg',saved)[:4]+cell('saturation_cell'))
                pE = pressure+p['capillary_curvature']*saturation**2/2
                actual = local_state(J,damage,hs,pE,m)
                assert abs(actual['pore_fraction']-worst['pore_fraction']) < 1e-12
                initial_J = float(np.linalg.det(deformation(0)))
                records.append(dict(case=case,time=time,element_global_id=worst['element_global_id'],
                    entity=worst['quadrature_entity'],reference_position=worst['reference_position'],
                    pressure=pE,fracture_density=hs,actual=actual,
                    pressure_zero_at_fixed_J_damage_and_h=local_state(J,damage,hs,0.,m),
                    initial_J_at_fixed_damage_h_and_pressure=local_state(initial_J,damage,hs,pE,m),
                    fully_damaged_at_actual_J=local_state(J,1.,hs,pE,m),
                    fully_damaged_exact_pore_fraction=1-m['reference_solid_fraction']/J))
        # The fully damaged mineral constraint is independent of pressure and h.
        for J in [.7,.8,1.]:
            for pressure in [-.2,0.,.2]:
                for hs in [0.,.1,1.]:
                    state = local_state(J,1.,hs,pressure,m)
                    error = abs(state['pore_fraction']-(1-m['reference_solid_fraction']/J))
                    assert error < 1e-14 and state['mineral_volume'] == 1.
                    controls.append(error)
        bindings += [receipt_path,diagnostic_path,exodus]
    result = dict(scope=__doc__,reconstruction_passed=True,records=records,
        fully_damaged_analytic_control_cases=len(controls),
        fully_damaged_maximum_analytic_defect=max(controls),
        physical_pore_closure_threshold_established=False,
        counterfactuals_are_not_coupled_solutions=True,
        opening_resolution_item9='outstanding',
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in bindings})
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output,[(r['case'],r['time'],r['actual']['damage'],r['actual']['pore_fraction'])
                  for r in records])


if __name__ == '__main__':
    main()
