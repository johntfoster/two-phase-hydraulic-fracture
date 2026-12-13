"""Quantify endpoint constraint work without granting propagation acceptance."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset, chartostring


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--mechanical', required=True)
    parser.add_argument('--diagnostic', required=True); parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    paths = [E/(n+'.json') for n in [args.case, args.mechanical, args.diagnostic]]
    run, raw, diagnostic = [json.loads(p.read_text()) for p in paths]
    assert raw['case'] == diagnostic['case'] == args.case
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for result in [run, raw, diagnostic]:
        for p, h in result['bindings'].items(): assert sha(p) == h, p
    field = Path('build/reference-model')/(args.case+'.e')
    with Dataset(field) as f:
        times = np.asarray(f['time_whole'][:])
        names = list(chartostring(f['name_nod_var'][:]))
        damage = np.asarray(f[f'vals_nod_var{names.index("d")+1}'][:])
        ids = np.unique(np.asarray(f['connect1'][:], int)[:, :4]-1)
        damage = damage[:, ids]
    assert len(times)-1 == len(raw['records']) == len(diagnostic['records'])
    units = run['parameters']['unit_scales_SI']
    energy_scale = units['pressure']*units['length']**2
    rows = []; constraint = damage_heat = total_heat = 0.
    for k, (original, measured) in enumerate(zip(raw['records'], diagnostic['records']), 1):
        assert original['time'] == measured['time'] == times[k]
        assert measured['saved_state_index'] == k
        dt = times[k]-times[k-1]
        dissipation = original['damage_dissipation']+original['darcy_heating']+original['intrinsic_shear_heating']
        scale = max(abs(original['material_pressure_potential_direction_power']), abs(dissipation),
                    abs(original['pressure_volume_work']+original['centered_pressure_fraction_face_work']), 1e-20)
        W = measured['endpoint_upper_constraint_work']
        raw_defect = original['absolute_weak_work_defect']
        accounted = abs(raw_defect+W)/scale
        omitted = abs(raw_defect)/scale
        reversed_sign = abs(raw_defect-W)/scale
        rows.append(dict(saved_state_index=k, time_s=times[k]*units['time'], dt_s=dt*units['time'],
            new_upper_unique_nodes=measured['new_upper_damage_nodes'],
            new_upper_element_corner_entries=original['new_upper_damage_vertices'],
            raw_relative_work_defect=omitted, relative_defect_with_measured_upper_work=accounted,
            relative_defect_with_wrong_sign_upper_work=reversed_sign,
            endpoint_upper_work_per_out_of_plane_length_J_per_m=W*dt*energy_scale,
            original_raw_step_passed=original['passed']))
        constraint += W*dt
        damage_heat += original['damage_dissipation']*dt
        total_heat += dissipation*dt
    active = [r for r in rows if r['new_upper_unique_nodes']]
    assert active
    assert all(r['relative_defect_with_measured_upper_work'] < raw['relative_work_gate'] for r in rows)
    assert all(r['raw_relative_work_defect'] > raw['relative_work_gate'] for r in active)
    assert all(r['relative_defect_with_wrong_sign_upper_work'] > raw['relative_work_gate'] for r in active)
    assert max(r['maximum_upper_wrong_sign_residual'] for r in diagnostic['records']) == 0.
    paths += [Path(__file__), field]
    output.write_text(json.dumps(dict(scope=__doc__, case=args.case, records=rows,
        measured_accounted_work_remainders_within_original_gate=True,
        original_relative_work_gate=raw['relative_work_gate'],
        maximum_relative_accounted_remainder=max(r['relative_defect_with_measured_upper_work'] for r in rows),
        omitted_and_reversed_upper_work_rejected_at_all_four_events=len(active) == 4,
        upper_endpoint_constraint_work_J_per_m=constraint*energy_scale,
        damage_viscous_heat_J_per_m=damage_heat*energy_scale,
        total_physical_dissipation_J_per_m=total_heat*energy_scale,
        endpoint_constraint_work_to_damage_viscous_heat=constraint/damage_heat if damage_heat else None,
        endpoint_constraint_work_to_total_physical_dissipation=constraint/total_heat if total_heat else None,
        minimum_nodal_damage_increment=float(np.min(np.diff(damage, axis=0))),
        nodal_damage_range=[float(damage.min()), float(damage.max())],
        maximum_reported_projected_damage_residual=max(r['maximum_projected_damage_residual'] for r in diagnostic['records']),
        endpoint_constraint_work_is_not_physical_heating=True,
        time_step_convergence_verified=False, full_constraint_acceptance_established=False,
        essential_and_fluid_work_acceptance_established=False, physical_opening_resolution_verified=False,
        existing_raw_failures_preserved=True, bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, 'endpoint/physical dissipation', constraint/total_heat, flush=True)


if __name__ == '__main__':
    main()
