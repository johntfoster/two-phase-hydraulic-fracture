"""Fixed-state quadrature sensitivity of a closed mechanical opening control.

This diagnostic does not re-equilibrate fields and cannot establish quadrature
convergence, a pressure peak, pore admissibility or physical flow resolution.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data
from integration_rule import rule
from verify_explicit_circular_native_history import fields
from audit_stable_gradient_circular_opening import exterior, integrals
from stable_gradient_circular_assembly import assemble
from audit_explicit_pressurized_equilibrium import inactive


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--work-gate', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence/(args.name+'.json')
    assert not output.exists()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    execution_path = evidence/(args.case+'.json')
    gate_path = evidence/(args.work_gate+'.json')
    execution = json.loads(execution_path.read_text())
    gate = json.loads(gate_path.read_text())
    assert execution['exit_code'] == 0 and execution['all_ranks_library_verified']
    assert gate['passed'] and gate['case'] == args.case
    for p, digest in gate['bindings'].items():
        assert sha(p) == digest, p
    p = execution['parameters']
    assert p['beta_s'] == 0 and p['stage'] == 'opening_control_loading'
    assert p['quadrature_type'] == 'GAUSS' and p['quadrature_order'] == 'FIFTH'
    field = Path('build/reference-model/wilson-landis')/(args.case+'.e')
    points, conn, nod, glob, times = fields(field)
    k = len(times)-1
    assert k > 0
    u = np.stack([nod['ux'][k], nod['uy'][k]], axis=-1)
    old_u = np.stack([nod['ux'][k-1], nod['uy'][k-1]], axis=-1)
    damage, old_damage = nod['d'][k], nod['d'][k-1]
    with Dataset(field) as dataset:
        global_names = list(chartostring(dataset['name_glo_var'][:]))
        pressure = float(dataset['vals_glo_var'][k, global_names.index('pressure_load')])
    amplitudes = np.array([glob['modal_'+str(i)][k] for i in range(1+2*p['modes'])])
    vertices = np.unique(conn[:, :4])
    fixed = (abs(points[vertices, 1]) < 1e-10) & (points[vertices, 0] <= p['half_length']+1e-10)
    free = np.stack([abs(points[:, 0]) > 1e-10, abs(points[:, 1]) > 1e-10], axis=-1)
    data = Data(G=np.array([p['G'], 0.]), K=np.array([p['K'], 0.]),
                Ks=np.array([p['K_s'], 1.]), phi0=np.array([p['reference_solid_fraction'], 0.]),
                Gc=np.array([p['Gc']/p['reference_solid_fraction'], 0.]),
                ell=np.full(2, p['ell_s']), shape=np.full(2, 1.01),
                fluid_bulk=np.zeros(2), capillary_offset=0., capillary_curvature=0.)
    records = []
    X = points[conn]
    reference_force = reference_damage = None
    for order in ['FIFTH', 'NINTH', 'ELEVENTH', 'FIFTEENTH']:
        q, w = rule(order, 'GAUSS')
        Ru, local, gradient = assemble(X, conn, len(points), u, damage, nod['pw'][k], data, q, w)
        Re, modal, *_ = exterior(X, conn, u, amplitudes, p, pressure, q, w)
        projected = inactive((local+gradient)[vertices], damage[vertices], old_damage[vertices], fixed)
        energy, volume, work = integrals(X, conn, u, damage, old_u, old_damage, pressure, data, q, w)
        force = (Ru+Re)[free]/p['opening_scale']
        scaled_damage = projected*p['damage_residual_scale']
        if reference_force is None:
            reference_force, reference_damage = force.copy(), scaled_damage.copy()
        record = dict(order=order, points_per_axis=len(q), energy=energy, water_volume=volume,
                      endpoint_increment_work=work,
                      normalized_mechanical_max=float(np.max(abs(force))),
                      normalized_modal_max=float(np.max(abs(modal)))/p['opening_scale'],
                      common_scaled_inactive_damage_l2=float(np.linalg.norm(scaled_damage)),
                      mechanical_change_from_executed_rule_max=float(np.max(abs(force-reference_force))),
                      scaled_damage_change_from_executed_rule_l2=float(np.linalg.norm(scaled_damage-reference_damage)))
        records.append(record)
        print(order, record, flush=True)
    baseline = gate['records'][-1]
    assert abs(records[0]['common_scaled_inactive_damage_l2']-baseline['common_scaled_inactive_damage_l2']) < 1e-20
    assert records[0]['normalized_mechanical_max'] < 1e-10
    assert records[0]['common_scaled_inactive_damage_l2'] < 1e-12
    for record in records:
        record['relative_energy_change_from_executed_rule'] = (record['energy']-records[0]['energy'])/abs(records[0]['energy'])
    paths = [Path(__file__), execution_path, gate_path, field]
    paths += [Path(__file__).with_name(n+'.py') for n in
              ['audit_stable_gradient_circular_opening', 'stable_gradient_circular_assembly',
               'stable_gradient_pressure_potential', 'circular_kgd_fields',
               'verify_explicit_circular_native_history', 'audit_explicit_pressurized_equilibrium',
               'verify_exterior_loaded_reference']]
    paths += [Path(__file__).parents[1]/n for n in ['model.py', 'integration_rule.py', 'damaged_grain_field_reference.py']]
    result = dict(scope=__doc__, case=args.case, diagnostic_completed=True, baseline_work_gate_reproduced=True,
                  time=float(times[k]), pressure=pressure, records=records,
                  fields_re_equilibrated=False, quadrature_convergence_verified=False,
                  pressure_peak_verified=False, physical_flow_resolution_verified=False,
                  next='Re-solve with refined quadrature and retain unchanged domain, force and work gates before convergence claims.',
                  bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
