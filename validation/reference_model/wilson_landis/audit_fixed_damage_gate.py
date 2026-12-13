"""Audit saved damage with the original absolute gate after a stopping study.

Only the audit's threshold metadata is substituted. Fields, constitutive data,
previous accepted states and the core assembly bytecode remain unchanged.
The solve's looser stopping threshold cannot weaken independent acceptance.
"""
from pathlib import Path
import argparse
import copy
import json
import types
import verify_saved_damage_kkt as core
from verify_saved_damage_history import SavedFrames


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--name', required=True)
    parser.add_argument('--all-states', action='store_true')
    a = parser.parse_args()
    out = Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not out.exists()
    frames = SavedFrames(a.case)
    p = frames.run['parameters']
    assert p['nl_abs_tol'] == 1e-11 and p['independent_damage_abs_gate'] == 1e-12
    inherited = p['native_recovery_inherited_frames']
    assert 1 < inherited < len(frames.times)
    selected = list(range(1 if a.all_states else inherited, len(frames.times)))

    def fixed_gate_read(case, state=-1):
        values = list(frames.read(case, state))
        run = copy.deepcopy(values[1])
        run['parameters']['nl_abs_tol'] = 1e-12
        values[1] = run
        return tuple(values)

    audit = types.FunctionType(core.audit.__code__, dict(core.audit.__globals__, read=fixed_gate_read))
    assert audit.__code__.co_code == core.audit.__code__.co_code
    records = []
    bindings = dict(frames.bindings)
    try:
        for index in selected:
            frames.current = index
            result = audit(a.case, a.case, False, index-1, None)
            assert result['gates']['common_scaled_inactive_damage_l2'] == 1e-12
            assert result['time'] == frames.times[index] and result['old_time'] == frames.times[index-1]
            bindings.update(result.pop('bindings'))
            result.update(state=index,previous_state=index-1)
            records.append(result)
            print(index,result['passed'],result['common_scaled_inactive_damage_l2'],flush=True)
            if not result['passed']:
                break
        frames.check_bindings()
        bindings.update({str(Path(__file__)):core.sha(__file__),
                         str(Path(__file__).with_name('verify_saved_damage_history.py')):core.sha(Path(__file__).with_name('verify_saved_damage_history.py'))})
        for path,digest in bindings.items():
            assert core.sha(path) == digest,path
        result = dict(records[-1],scope=__doc__,case=a.case,records=records,
            passed=len(records)==len(selected) and all(v['passed'] for v in records),
            solver_nl_abs_tol=1e-11,independent_damage_abs_gate=1e-12,
            selected_states=selected,all_noninitial_saved_states_selected=a.all_states,
            all_requested_states_audited=len(records)==len(selected),
            original_damage_audit_bytecode_unchanged=True,physical_gate_weakened=False,bindings=bindings)
        out.write_text(json.dumps(result,indent=2)+'\n')
        print(out,result['passed'],flush=True)
        assert result['passed'],'Preserve failure at the original independent damage gate.'
    finally:
        frames.dataset.close()


if __name__ == '__main__':
    main()
