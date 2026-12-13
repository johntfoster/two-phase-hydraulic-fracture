"""Measure short-interval temporal sensitivity from a shared damaged state.

Require three solved histories, their six physical checks and explicit native
readbacks. Measure pressure, a damage contour, energy and displacement traces
at one common injected volume. A local difference ratio is not a global time
convergence rate or a bound for the fine mesh.
"""
from pathlib import Path
import argparse
import gc
import json
import os

import numpy as np
from circular_kgd_fields import Fields
from rectangular_core_lookup import RectangularCore
from extract_graded_circular_kgd_profiles_r2 import tips
from compare_joint_startup_scales import section
from verify_kgd_bracket_prefix import checked, sha


def integrate(field, state, order):
    points, weights = np.polynomial.legendre.leggauss(order)
    elements = np.arange(len(field.conn))
    value = 0.
    for x, wx in zip(points, weights):
        for y, wy in zip(points, weights):
            s = field.state(state, elements, x, y, material=True)
            value += float(np.sum(wx * wy * s['reference_det'] * s['energy']))
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', required=True)
    parser.add_argument('--qualification', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--cpu', type=int, required=True)
    args = parser.parse_args()
    os.sched_setaffinity(0, {args.cpu})
    E = Path('validation/evidence/reference-model')
    plan_path = Path(args.plan)
    plan = checked(plan_path)
    qualification_path = Path(args.qualification)
    qualification = checked(qualification_path)
    assert qualification['passed']
    assert qualification['qualified_cases'] == [row['name'] for row in plan['cases']]
    output = E / (args.name + '.json')
    assert not output.exists()
    paths = [Path(__file__), plan_path, qualification_path,
             Path(__file__).with_name('circular_kgd_fields.py'),
             Path(__file__).with_name('batched_pressure_potential.py'),
             Path(__file__).with_name('rectangular_core_lookup.py'),
             Path(__file__).with_name('extract_graded_circular_kgd_profiles_r2.py')]
    source = Fields(plan['source_case'])
    assert source.times[0] == 0
    source_run = checked(source.receipt_path)
    source_deck = Path(source_run['command'][source_run['command'].index('-i') + 1])
    paths += [source.receipt_path, source.exodus, source_deck]
    x = np.linspace(0., min(40., source.p['core_half_width']), 321)
    heights = [.5, 1., 2.]
    assert max(heights) <= source.p['core_height']
    core = RectangularCore(source.X, source.p['core_half_width'], source.p['core_height'])
    locations = [core.locate(x, y) for y in heights]
    records = []
    for row in plan['cases']:
        case = row['name']
        run_path = E / (case + '.json')
        run = checked(run_path)
        assert run['passed'] and run['exit_code'] == 0
        assert run['controlled_temporal_experiment']
        assert run['combined_history_inherited_prefix_exact']
        assert run['library_sha256'] == source_run['library_sha256']
        suite_path = E / (case + '-constraint-audits-r3-execution.json')
        suite = checked(suite_path)
        assert suite['passed'] and suite['physical_tolerances_unchanged']
        assert len(suite['stages']) == 6
        for stage in suite['stages']:
            assert stage['exit_code'] == 0 and checked(stage['receipt'])['passed']
            paths.append(Path(stage['receipt']))
        native_path = E / (case + '-end-explicit-native-readback-r1.json')
        native = checked(native_path)
        assert native['exact_native_replay_verified']
        assert Path(native['command'][native['command'].index('--recover') + 1]).resolve() == Path(run['native_checkpoint_path']).resolve()
        field = Fields(case)
        np.testing.assert_array_equal(field.points, source.points)
        np.testing.assert_array_equal(field.conn, source.conn)
        np.testing.assert_array_equal(field.times[:len(source.times)], source.times)
        for key in source.nodal:
            np.testing.assert_array_equal(field.nodal[key][:len(source.times)], source.nodal[key])
        for key in source.cell:
            np.testing.assert_array_equal(field.cell[key][:len(source.times)], source.cell[key])
        deck = Path(run['command'][run['command'].index('-i') + 1])
        for title in ['Problem', 'Mesh', 'Variables', 'AuxVariables', 'Materials',
                      'Kernels', 'DGKernels', 'BCs', 'Bounds', 'ScalarKernels',
                      'DiracKernels', 'UserObjects', 'AuxKernels', 'Postprocessors']:
            assert section(deck.read_text(), title) == section(source_deck.read_text(), title), title
        endpoint = field.times[-1] / field.p['time_scale']
        assert abs(endpoint - plan['matched_normalized_interval'][-1]) < 1e-12
        traces = []
        for y, (elements, xi, eta) in zip(heights, locations):
            N = field.state(-1, elements, xi, eta)['N']
            current = np.einsum('en,eni->ei', N, field.u[-1, elements])[:, 1]
            initial = np.einsum('en,eni->ei', N, source.u[0, elements])[:, 1]
            traces.append(dict(reference_y=y,reference_x=x.tolist(),
                               normalized_uy_increment=((current-initial)/field.p['opening_scale']).tolist()))
        energy = [dict(order=q,quarter_reference_energy=integrate(field,-1,q)) for q in [3,5]]
        record = dict(case=case,normalized_dt=row['normalized_dt'],
                      normalized_endpoint=float(endpoint),
                      new_accepted_steps=len(field.times)-len(source.times),
                      pressure=float((field.global_values['pressure_continuous'][-1]+field.global_values['pressure_enrichment'][-1])/field.p['sigma0']),
                      half_damage_tip=tips(field,.5)[-1],
                      energy=energy,displacement_traces=traces)
        records.append(record)
        paths += [run_path,suite_path,native_path,field.exodus,deck]
        print(case,'pressure',record['pressure'],'tip',record['half_damage_tip'],flush=True)
        del field
        gc.collect()
    comparisons = []
    for coarse, fine in zip(records, records[1:]):
        assert abs(coarse['normalized_dt']/fine['normalized_dt']-2) < 1e-12
        differences = {}
        for key in ['pressure','half_damage_tip']:
            differences[key] = dict(signed=fine[key]-coarse[key],relative=(fine[key]-coarse[key])/fine[key])
        differences['quarter_reference_energy'] = [dict(order=a['order'],signed=b['quarter_reference_energy']-a['quarter_reference_energy'],relative=(b['quarter_reference_energy']-a['quarter_reference_energy'])/b['quarter_reference_energy']) for a,b in zip(coarse['energy'],fine['energy'])]
        profiles = []
        for a,b in zip(coarse['displacement_traces'],fine['displacement_traces']):
            delta=np.asarray(b['normalized_uy_increment'])-a['normalized_uy_increment']
            denominator=float(np.trapezoid(np.asarray(b['normalized_uy_increment'])**2,x))
            assert denominator>0
            profiles.append(dict(reference_y=a['reference_y'],maximum_absolute=float(max(abs(delta))),relative_L2=float(np.sqrt(np.trapezoid(delta*delta,x)/denominator))))
        comparisons.append(dict(coarse=coarse['case'],fine=fine['case'],differences=differences,displacement_trace_differences=profiles))
    apparent = {}
    for key in ['pressure','half_damage_tip']:
        a=records[1][key]-records[0][key];b=records[2][key]-records[1][key]
        floor=100*np.finfo(float).eps*max(abs(r[key]) for r in records)
        resolved=bool(min(abs(a),abs(b))>floor)
        apparent[key]=dict(monotone=bool(a*b>0),differences_above_roundoff_floor=resolved,
                           roundoff_floor=float(floor),
                           local_difference_ratio=None if not resolved else float(a/b),
                           apparent_order=None if not resolved or a*b<=0 else float(np.log2(abs(a/b))))
    output.write_text(json.dumps(dict(scope=__doc__,passed=True,records=records,
        adjacent_comparisons=comparisons,local_difference_ratios=apparent,
        all_physical_rows_and_inherited_states_identical=True,
        all_cases_six_checks_and_explicit_native_readbacks_passed=True,
        reference_height_traces_are_not_physical_apertures=True,
        short_interval_from_shared_damaged_state=True,
        complete_history_time_convergence_verified=False,
        fine_mesh_temporal_convergence_verified=False,production_settings_changed=False,
        full_KGD_agreement_verified=False,physical_opening_range_verified=False,
        bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(output,flush=True)


if __name__=='__main__':
    main()
