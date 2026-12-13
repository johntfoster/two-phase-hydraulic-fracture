"""Bind complete source/replay audits before adopting a copied native state.

Qualification covers the named state and its tested overlapping step only.
It establishes neither parent execution completion nor timestep convergence.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import math
from accepted_history_snapshot import require_closed_history_data


KINDS = ['domain', 'mass', 'damage-ledger', 'constrained-work',
         'fluid-work', 'fluid-constraint-work']


def validate_bundle(case, times, gates):
    assert len(times) >= 2 and all(math.isfinite(t) for t in times)
    assert all(b > a for a, b in zip(times[:-1], times[1:]))
    for kind in KINDS:
        gate = gates[kind]
        assert gate['case'] == case, kind
        assert gate.get('normal_cone_ledger_passed' if kind == 'damage-ledger' else 'passed') is True, kind
        if kind == 'mass':
            assert gate['steps'] == len(times)-1
            assert abs(gate['final_time']-times[-1]) < 1e-12
            assert not gate['negative_control_omitted_facets']
        else:
            records = gate['history' if kind == 'domain' else 'records']
            expected = times if kind == 'domain' else times[1:]
            assert len(records) == len(expected), kind
            assert all(math.isfinite(row['time']) and abs(row['time']-t) < 1e-12
                       for row, t in zip(records, expected)), kind
    assert gates['domain']['every_saved_state']
    mechanical = gates['constrained-work']
    assert mechanical['relative_work_gate'] == 2e-6
    assert mechanical['damage_normal_cone_work_accounted']
    assert mechanical['constraint_work_is_not_physical_heating']
    assert mechanical['essential_work_accounted']
    assert mechanical['exact_zero_phase_boundary_verified']
    assert not mechanical['omit_fraction_gradient']
    assert gates['fluid-work']['relative_chemical_mass_gate'] == 2e-6
    cone = gates['fluid-constraint-work']
    assert cone['original_chemical_mass_gate'] == cone['original_mechanical_work_gate'] == 2e-6
    assert cone['reconstruction_comparison_gate'] == 1e-11
    assert cone['constraint_work_is_not_physical_heating']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture'); parser.add_argument('replay')
    parser.add_argument('--field-gate', required=True)
    parser.add_argument('--source-prefix', required=True)
    parser.add_argument('--replay-prefix', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    paths = [Path(__file__), Path(__file__).with_name('accepted_history_snapshot.py')]
    def read(name):
        path = E/(name+'.json'); paths.append(path)
        data = json.loads(path.read_text())
        for source, expected in data['bindings'].items():
            assert hashlib.sha256(Path(source).read_bytes()).hexdigest() == expected, source
        return data
    source = read(args.capture); native = read(args.capture+'-native-checkpoint')
    replay = read(args.replay); fields = read(args.field_gate)
    assert require_closed_history_data(source) and source['accepted_history_snapshot']
    assert native['copy_complete'] and native['snapshot_case'] == args.capture
    assert replay['exit_code'] == 0 and replay['all_ranks_library_verified']
    assert source['library_sha256'] == native['library_sha256'] == replay['library_sha256']
    for case, run in [(args.capture, source), (args.replay, replay)]:
        p = run['parameters']
        assert p['gas'] == 0 and p['grain_compliance_choice'] == 'physical'
        assert p['beta_s'] == p['material']['beta_s'] == 1/p['material']['K_s']
        library = Path(p['app']).resolve().parent/'lib/libfour_phase_fracture-opt.so.0'
        assert hashlib.sha256(library.read_bytes()).hexdigest() == native['library_sha256']
        deck = Path('.agent-runtime/reference-model')/case/'flow.i'
        assert hashlib.sha256(deck.read_bytes()).hexdigest() == run['input_sha256']
        variables = deck.read_text().split('[Variables]\n',1)[1].split('\n[]',1)[0]
        assert variables.index('  [d]\n') < variables.index('  [pressure_gauge]\n')
        paths.extend([deck, library])
    assert replay['parameters']['native_restart_from'] == args.capture
    assert fields['passed'] and fields['capture_case'] == args.capture and fields['case'] == args.replay
    assert fields['source_overlap_stable_double_capture'] and fields['pressure_and_saturation_gauges_included']
    assert fields['checkpoint_initial_and_one_step_replay_verified']
    assert fields['absolute_gate'] == 5e-11
    assert 0 <= fields['maximum_absolute_field_difference'] < 5e-11
    bundles = {}
    controls = []
    for family, case, run, prefix in [('source', args.capture, source, args.source_prefix),
                                     ('replay', args.replay, replay, args.replay_prefix)]:
        times = [float(row['time']) for row in run['history']]
        gates = {kind:read(prefix+kind+'-r1') for kind in KINDS}
        validate_bundle(case, times, gates)
        bundles[family] = dict(case=case, states=len(times), intervals=len(times)-1,
                               start=times[0], end=times[-1], full_history_gates_passed=True)
        for defect in ['wrong_case', 'missing_last_interval', 'failed_nodal_force', 'omitted_fraction_gradient']:
            bad = copy.deepcopy(gates)
            if defect == 'wrong_case': bad['mass']['case'] = 'other-case'
            if defect == 'missing_last_interval': bad['fluid-work']['records'].pop()
            if defect == 'failed_nodal_force': bad['damage-ledger']['normal_cone_ledger_passed'] = False
            if defect == 'omitted_fraction_gradient': bad['constrained-work']['omit_fraction_gradient'] = True
            try: validate_bundle(case,times,bad)
            except AssertionError: controls.append(dict(family=family, defect=defect,rejected=True))
            else: raise AssertionError(f'Invalid qualification accepted: {defect}')
    assert abs(native['expected_initial_time']-bundles['source']['end']) < 1e-12
    assert abs(bundles['replay']['start']-bundles['source']['end']) < 1e-12
    assert bundles['replay']['states'] == 2
    result = dict(scope=__doc__, passed=True,capture_case=args.capture,replay_case=args.replay,
        native_state_and_tested_overlap_qualified=True,checkpoint_base=native['checkpoint_base'],
        library_sha256=native['library_sha256'],qualified_time=native['expected_initial_time'],
        bundles=bundles,negative_controls=controls,
        parent_execution_complete=False,time_step_convergence_verified=False,
        physical_propagation_or_opening_verified=False,
        bindings={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths})
    output.write_text(json.dumps(result,indent=2)+'\n'); print(output)


if __name__ == '__main__':
    main()
