"""Compare an audited KGD history with the exact prefix of a longer history.

For the same-spacing extent control, require every saved time in the shorter
history to match the longer history's initial time sequence. Select only
states in that verified prefix and retain independent prepared initial states,
physical equations and all six audits. Later states of the longer history
cannot affect earlier backward-Euler states. This diagnostic establishes
neither mesh/time convergence nor agreement at a stage not yet attained.
"""
from pathlib import Path
import argparse
import json
import numpy as np
from circular_kgd_fields import Fields
from compare_joint_startup_scales import checked, sha, section
from kgd_saved_stage_selection import saved_time_pairs
from kgd_prescribed_seed_equivalence import compare_equation_sections
from rectangular_core_lookup import RectangularCore
from common_core_quadrature import common_quadrature


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--coarse-summary', required=True)
    parser.add_argument('--fine-summary', required=True)
    parser.add_argument('--times', type=float, nargs='+', required=True)
    parser.add_argument('--coarse-initial-transfer')
    parser.add_argument('--fine-initial-transfer')
    parser.add_argument('--same-field-control', action='store_true')
    parser.add_argument('--comparison-core-width', type=float, required=True)
    parser.add_argument('--same-spacing-extent-control', action='store_true')
    parser.add_argument('--name', required=True)
    a = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    out = E/(a.name+'.json')
    assert not out.exists()
    paths = [Path(__file__), Path(__file__).with_name('common_core_quadrature.py'),
        Path(__file__).with_name('rectangular_core_lookup.py'),
        Path(__file__).with_name('circular_kgd_fields.py'),
        Path(__file__).with_name('compare_joint_startup_scales.py')]
    fields = []
    for name in [a.coarse_summary, a.fine_summary]:
        path = E/(name+'.json')
        summary = checked(path)
        assert summary['passed'] and (summary.get('original_physical_gates_unchanged') or
            (summary.get('damage_constraint_work_accounted') and summary.get('physical_tolerances_unchanged')))
        rows = {r.get('label', r.get('stage')):r for r in summary['stages']}
        assert set(rows) == {'common-damage','damage-history','mass','admissibility','work','matrix-storage'}
        for key, row in rows.items():
            gate = checked(row['receipt'])
            assert row['exit_code'] == 0 and gate['passed'] and gate['case'] == summary['case']
            if key == 'mass':
                assert gate['scalar_precision_qualification']['passed']
                assert gate['original_mass_audit_bytecode_unchanged']
            if key == 'work':
                assert gate['relative_work_gate'] == 2e-6
            if key == 'admissibility':
                assert gate['raw_fields_used_without_clipping']
            if key == 'damage-history':
                assert gate['all_noninitial_saved_states_selected'] and gate['all_requested_states_audited']
            if key == 'common-damage':
                assert gate['gates']['common_scaled_inactive_damage_l2'] == 1e-12
            paths.append(Path(row['receipt']))
        f = Fields(summary['case'])
        run = checked(f.receipt_path)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        fields.append(f)
        paths += [path, f.receipt_path, f.exodus]
    c, f = fields
    if a.same_field_control:
        assert c.receipt_path == f.receipt_path
    elif a.same_spacing_extent_control:
        assert c.p['spacing'] == f.p['spacing']
        assert c.p['core_half_width'] != f.p['core_half_width']
        assert c.p['prepared_case'] != f.p['prepared_case']
        assert len(f.times) <= len(c.times), 'The second history must be a prefix.'
        np.testing.assert_allclose(c.times[:len(f.times)]/c.p['time_scale'],
            f.times/f.p['time_scale'], rtol=0, atol=1e-12)
        assert max(a.times) <= f.times[-1]/f.p['time_scale'] + 1e-12
    else:
        assert c.p['spacing'] > f.p['spacing']
        assert f.p['prepared_case'] != c.p['prepared_case']
    for g, name in zip(fields, [a.coarse_initial_transfer, a.fine_initial_transfer]):
        assert name, 'Verify each retained initial state against its own preparation.'
        transfer = E/(name+'.json')
        gate = checked(transfer)
        assert gate['passed'] and gate['case'] == g.receipt_path.stem
        assert gate['prepared_case'] == g.p['prepared_case']
        assert gate['own_prepared_state_used'] and gate['exact_coordinate_mapping']
        assert not gate['solution_values_interpolated']
        paths.append(transfer)
    decks = [Path(g.receipt['command'][g.receipt['command'].index('-i')+1]) for g in fields]
    texts = [p.read_text() for p in decks]
    sections = ['Kernels','DGKernels','ScalarKernels','BCs','Bounds','Materials','Variables']
    bound_equivalence = compare_equation_sections(*texts, sections)
    paths.append(Path(__file__).with_name('kgd_prescribed_seed_equivalence.py'))
    paths += decks
    assert c.receipt['library_sha256'] == f.receipt['library_sha256']
    keys = ['regime','G','K','K_s','Gc','ell_s','reference_solid_fraction','water_bulk',
        'beta_s','viscosity','permeability','Q_full_per_unit_height','opening_scale',
        'darcy_exponent','cutoff_stretch','Eprime','nu','ell0','time_scale','radius','modes','exterior_G','exterior_K','initial_half_length',
        'nl_abs_tol','nl_rel_tol','residual_row_scaling','pressure_row_scaling_factor',
        'apparent_viscosity_geometry','flow_specialization','core_height']
    for key in keys:
        assert c.p[key] == f.p[key], key
    assert c.p['beta_s'] == 0 and c.p['nl_abs_tol'] == 1e-12
    pairs = saved_time_pairs(c.times/c.p['time_scale'], f.times/f.p['time_scale'], a.times)
    paths.append(Path(__file__).with_name('kgd_saved_stage_selection.py'))
    assert 0 < a.comparison_core_width <= min(g.p['core_half_width'] for g in fields)
    if not (a.same_field_control or a.same_spacing_extent_control):
        assert c.p['core_half_width'] == f.p['core_half_width']
    cores = [RectangularCore(g.X, a.comparison_core_width, g.p['core_height']) for g in fields]
    area = a.comparison_core_width*c.p['core_height']
    records = []
    for pair in pairs:
        kc, kf = pair['indices']
        sums = {}
        measured_area = 0.
        for x, y, dv in common_quadrature(*cores):
            vals = []
            measured_area += float(dv.sum())
            for g, core, k in zip(fields, cores, [kc, kf]):
                e, xi, eta = core.locate(x, y)
                s = g.state(k, e, xi, eta)
                u = np.einsum('en,eni->ei', s['N'], g.u[k,e])
                du = np.einsum('en,eni->ei', s['N'], g.u[k,e]-g.u[0,e])
                vals.append(dict(displacement=u, displacement_increment=du,
                    pressure=s['pressure'], relative_volume_flux=s['q'], damage=s['d']))
            for key in vals[0]:
                left, right = [v[key] for v in vals]
                square = lambda v: np.sum(v*v, axis=-1) if v.ndim == 2 else v*v
                row = sums.setdefault(key, dict(error=0., fine=0., maximum_sampled_absolute_difference=0.))
                row['error'] += float(dv@square(left-right))
                row['fine'] += float(dv@square(right))
                row['maximum_sampled_absolute_difference'] = max(row['maximum_sampled_absolute_difference'], float(np.max(abs(left-right))))
        np.testing.assert_allclose(measured_area, area, rtol=1e-13, atol=1e-10)
        metrics = {key:dict(absolute_reference_core_L2_difference=float(np.sqrt(v['error'])),
            fine_reference_core_L2_norm=float(np.sqrt(v['fine'])),
            relative_L2_difference=None if v['fine'] == 0 else float(np.sqrt(v['error']/v['fine'])),
            maximum_sampled_absolute_difference=v['maximum_sampled_absolute_difference']) for key,v in sums.items()}
        if a.same_field_control:
            assert all(v['absolute_reference_core_L2_difference'] == 0 for v in metrics.values())
        records.append(dict(**pair, metrics=metrics))
    paths.append(Path(__file__).resolve().parents[1]/'transverse_mesh.py')
    result = dict(scope=__doc__, diagnostic_completed=True, same_field_control=a.same_field_control,
        coarse_case=c.receipt_path.stem, fine_case=f.receipt_path.stem,
        matched_physical_parameters=keys, spacings=[c.p['spacing'],f.p['spacing']],
        same_spacing_extent_control=a.same_spacing_extent_control,
        actual_mesh_core_widths=[g.p['core_half_width'] for g in fields],
        identical_complete_saved_time_histories_required=False,
        identical_complete_shorter_history_prefix_required=a.same_spacing_extent_control,
        compared_history_frame_counts=[len(c.times),len(f.times)],
        longer_history_future_states_used=False,
        integration_domain=dict(reference_x=[0,a.comparison_core_width],reference_y=[0,c.p['core_height']],area=area),
        integration='Three-point tensor Gaussian quadrature on every cell of the union of actual core edge grids; edge coordinates rounded to12decimal places',
        independently_prepared_initial_states=not a.same_field_control,
        compared_equation_sections=sections, prescribed_seed_bound_equivalence=bound_equivalence,
        saved_states_selected_without_interpolation=True,
        initial_state_included_separately=True, matching_stage_kind='physical time; not equal crack length',
        temporal_accuracy_verified=False,
        solution_transferred_between_meshes=False, records=records,
        whole_domain_spatial_convergence_verified=False, full_KGD_agreement_verified=False,
        physical_opening_resolution_verified=False, bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out, flush=True)


if __name__ == '__main__':
    main()
