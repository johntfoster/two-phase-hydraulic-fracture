"""Compare saved current-normal openings and phase profiles on different meshes.

Require identical physical inputs and matched accepted time/injected mass.
Match distances behind each case's own tip. Report the predeclared spatial
accuracy targets, actual current spacings and sampling estimates separately.
The comparison does not establish physical sides, propagation or slit validity.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import numpy as np
from opening_profile_comparison import compare_profiles

E = Path('validation/evidence/reference-model')


def injected_mass(run, time):
    p = run['parameters']
    times = np.array([float(row['time']) for row in run['history']])
    indices = np.flatnonzero(abs(times-time) < 1e-12)
    if len(indices) != 1:
        raise ValueError('Comparison time must identify one accepted state.')
    k = int(indices[0])
    start = p.get('source_start_time', p['dt'])
    start = p['dt'] if start is None else start
    elapsed = np.diff(times[:k+1]) @ (times[1:k+1] > start+1e-10)
    gas = p['gas_source_fraction']
    return dict(g=float(p['rate']*gas*elapsed), w=float(p['rate']*(1-gas)*elapsed))


def require_same_physics(a, b):
    pa, pb = a['parameters'], b['parameters']
    keys = ['material', 'unit_scales_SI', 'grain_compliance_choice', 'beta_s',
            'gas', 'gas_source_fraction', 'rate', 'dt', 'source_start_time', 'well_half_width',
            'quadrature_order', 'matched', 'freeze', 'condense_solid_velocity',
            'point_trace', 'viscosity_units', 'intrinsic_pressure_work_evaluation']
    for key in keys:
        if pa[key] != pb[key]:
            raise ValueError('Different physical or discretization input: '+key)
    if a['library_sha256'] != b['library_sha256']:
        raise ValueError('Different compiled libraries require a separate equivalence qualification.')
    if pa['matched'] or pa['grain_compliance_choice'] != 'physical':
        raise ValueError('Require the physical-compliance intrinsic-flow family.')


def canonical_loading_deck(text):
    # Only the two independently verified mesh/initial-field paths may differ.
    # Every residual, boundary, stabilization and solver declaration is retained.
    for name, kind, field in [('domain', 'FileMeshGenerator', 'file'),
                              ('prepared_fields', 'SolutionUserObject', 'mesh')]:
        pattern = re.compile(r'^  \['+name+r'\]\n(.*?)^  \[\]\n', re.M | re.S)
        found = list(pattern.finditer(text))
        if not found:
            continue
        if len(found) != 1:
            raise ValueError('Ambiguous input block: '+name)
        block = found[0]
        if '    type = '+kind+'\n' not in block[1]:
            continue
        body, count = re.subn(r'^    '+field+r' = [^\n]+$',
                             '    '+field+' = VERIFIED_MESH_SPECIFIC_PATH', block[1], flags=re.M)
        if count != 1:
            raise ValueError('Require one mesh-specific path in '+name)
        text = text[:block.start(1)]+body+text[block.end(1):]
    return text


def station_key(row):
    return (float(row['own_tip_distance']['requested_current_distance']), row.get('interval_kind'))


def errors_meet_target(comparison):
    opening = comparison['opening_or_interval_relative_difference']
    flux = comparison['integrals']['relative_volume_flux']
    velocities = [v for key in ['intrinsic_velocity', 'relative_velocity']
                  for v in comparison['quantities'][key]]
    def below(relative, absolute, target):
        return absolute == 0 if relative is None else relative <= target
    return dict(opening_2percent=opening is not None and opening <= .02,
        each_phase_flux_2percent=all(below(v['relative_difference'], v['absolute_difference'], .02) for v in flux),
        each_phase_velocity_L2_5percent=all(below(v['relative_L2'], v['normalized_L2_absolute'], .05) for v in velocities),
        each_phase_velocity_peak_difference_5percent=all(below(v['pointwise_relative_difference_peak'], v['pointwise_absolute_difference_peak'], .05) for v in velocities))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('coarse'); p.add_argument('fine')
    p.add_argument('--coarse-opening', required=True); p.add_argument('--fine-opening', required=True)
    p.add_argument('--name', required=True)
    p.add_argument('--allow-same-case-diagnostic', action='store_true')
    args = p.parse_args(); output = E/(args.name+'.json'); assert not output.exists()
    cache = {}; paths = [Path(__file__), Path(__file__).with_name('opening_profile_comparison.py')]
    def sha(path):
        path = Path(path)
        if str(path) not in cache:
            cache[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
        return cache[str(path)]
    def read(stem, passed=False):
        path = E/(stem+'.json'); j = json.loads(path.read_text())
        if passed: assert j['passed'], str(path)
        for q, h in j.get('bindings', {}).items(): assert sha(q) == h, q
        paths.append(path); return j
    for stem in ['opening-profile-refinement-comparison-controls-r1', 'opening-profile-recorded-data-compatibility-r1']:
        read(stem, True)
    profiles = [read(stem) for stem in [args.coarse, args.fine]]
    openings = [read(stem) for stem in [args.coarse_opening, args.fine_opening]]
    runs = [read(profile['case']) for profile in profiles]
    require_same_physics(*runs)
    decks = [Path('.agent-runtime/reference-model')/profile['case']/'flow.i' for profile in profiles]
    for run, deck in zip(runs, decks):
        assert sha(deck) == run['input_sha256']
    if canonical_loading_deck(decks[0].read_text()) != canonical_loading_deck(decks[1].read_text()):
        raise ValueError('Loading decks differ beyond verified mesh and prepared-field paths.')
    paths.extend(decks)
    same = profiles[0]['case'] == profiles[1]['case']
    assert not same or args.allow_same_case_diagnostic
    assert profiles[0]['phases'] == profiles[1]['phases']
    for profile, opening, run in zip(profiles, openings, runs):
        assert profile['case'] == opening['case'] == run['parameters']['name']
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        assert profile['phase_profiles_at_both_quadratures_retained']
        gates = read(profile['case']+'-audits-r1-execution', True)
        assert len(gates['stages']) == 8
        for stage in gates['stages']:
            j = read(Path(stage['receipt']).stem)
            if stage['label'] == 'mechanical': assert j.get('records') and 'error' not in j
            elif stage['label'] == 'damage-ledger': assert j['normal_cone_ledger_passed']
            else: assert j['passed']
    times = [sorted({float(r['time']) for r in profile['records']}) for profile in profiles]
    assert len(times[0]) == len(times[1]) == 1
    np.testing.assert_allclose(times[0], times[1], rtol=0, atol=1e-12)
    masses = [injected_mass(run, time[0]) for run, time in zip(runs, times)]
    np.testing.assert_allclose(list(masses[0].values()), list(masses[1].values()), rtol=0, atol=1e-14)
    first = {station_key(r): r for r in profiles[0]['records']}
    second = {station_key(r): r for r in profiles[1]['records']}
    assert len(first) == len(profiles[0]['records']) and len(second) == len(profiles[1]['records'])
    geometry = [{float(r['own_tip_distance']['requested_current_distance']): r for r in op['records']} for op in openings]
    records = []
    for key in sorted(first.keys() | second.keys(), key=lambda x: (x[0], str(x[1]))):
        row = dict(distance_behind_own_tip=key[0], interval_kind=key[1])
        a, b = first.get(key), second.get(key)
        if a is None or b is None or 'profile' not in a or 'profile' not in b:
            row.update(compared=False, reason='Missing or unavailable station retained.'); records.append(row); continue
        for r in [a, b]:
            assert abs(r['own_tip_distance']['measured_current_distance']-key[0]) < 1e-10
        comparison = compare_profiles(a['profile'], b['profile'])
        gs = [g[key[0]] for g in geometry]
        candidates = [g.get('candidate_opening_current_geometry') for g in gs]
        widths = [g['opening'] if g else None for g in candidates]
        opening_error = (None if widths[0] is None or widths[1] in [None, 0.]
                         else abs(widths[0]-widths[1])/abs(widths[1]))
        # A wide sampling window is not the measured displacement opening.
        accuracy = dict(comparison, opening_or_interval_relative_difference=opening_error)
        row.update(compared=True, comparison=comparison,
            measured_opening_relative_difference=opening_error,
            working_spatial_targets=errors_meet_target(accuracy),
            reference_stations=[a['reference_station'], b['reference_station']],
            current_normals=[a['current_normal'], b['current_normal']],
            current_opening_geometry=[g.get('candidate_opening_current_geometry') for g in gs],
            side_fit_candidate_ranges=[g.get('candidate_opening_range') for g in gs],
            damage_band_widths=[g['damage_band_widths'] for g in gs],
            excess_normal_strain_localization=[g['excess_normal_strain_localization'] for g in gs],
            phase_flow_and_heating_localization=[r['phase_diagnostics'] for r in [a,b]],
            source_sampling_comparisons=[r['profile_quadrature8_to16_comparison'] for r in [a,b]],
            physical_sides_accepted=False, slit_conductance_comparison_accepted=False)
        records.append(row)
    result = dict(passed=True, scope=__doc__, coarse=profiles[0]['case'], fine=profiles[1]['case'],
        same_case_diagnostic=same, distinct_mesh_convergence_verified=False,
        loading_rows_identical_except_mesh_and_prepared_field_paths=True,
        phases=profiles[0]['phases'], time=times[0][0], unit_scales_SI=runs[0]['parameters']['unit_scales_SI'],
        cumulative_injected_phase_masses_nd=masses, matched_time_and_injected_mass=True,
        station_convention='Each run own tip, same current arclength behind tip.', records=records,
        physical_opening_range_verified=None, propagation_verified=False,
        physical_sides_accepted=False, opening_resolution_item9='outstanding',
        bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2)+'\n'); print(output)


if __name__ == '__main__': main()
