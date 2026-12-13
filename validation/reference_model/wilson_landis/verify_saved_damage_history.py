"""Replay the existing damage inequality at each accepted loading frame.

Trace: eq:ct-damage and eq:ct-irreversibility. The assembled damage audit and
its gates are unchanged. Read the selected current frame and its actual previous
frame from one closed, successfully executed, zero-compliance benchmark.
Initial equilibrium, phase balances and work require their separate checks.
"""
from pathlib import Path
import argparse
import json
import types

import numpy as np
from netCDF4 import Dataset, chartostring

import verify_saved_damage_kkt as core


class SavedFrames:
    def __init__(self, case):
        self.case = case
        self.receipt = Path('validation/evidence/reference-model')/(case+'.json')
        self.run = json.loads(self.receipt.read_text())
        assert self.run['exit_code'] == 0 and self.run['all_ranks_library_verified']
        self.bindings = dict(self.run['bindings'])
        self.bindings[str(self.receipt)] = core.sha(self.receipt)
        self.check_bindings()
        self.path = Path('build/reference-model/wilson-landis')/(case+'.e')
        assert str(self.path) in self.bindings
        self.dataset = Dataset(self.path)
        f = self.dataset
        assert f['connect1'].elem_type == 'QUAD9'
        self.conn = np.asarray(f['connect1'][:], int)-1
        self.points = np.column_stack([f['coordx'][:], f['coordy'][:]])
        self.times = np.asarray(f['time_whole'][:])
        assert len(self.times) > 1 and np.all(np.isfinite(self.times))
        assert np.all(np.diff(self.times) > 0)
        self.names = list(chartostring(f['name_nod_var'][:]))
        assert all(name in self.names for name in ['ux', 'uy', 'd', 'pw'])
        enames = list(chartostring(f['name_elem_var'][:]))
        self.pressure = f'vals_elem_var{enames.index("pressure_cell")+1}eb1'
        self.current = None

    def check_bindings(self):
        for path, digest in self.bindings.items():
            assert core.sha(path) == digest, path

    def read(self, case, state=-1):
        assert case == self.case
        index = self.current if state == -1 else state
        assert index is not None and 0 <= index < len(self.times)
        f = self.dataset
        nodal = {}
        for name in ['ux', 'uy', 'd', 'pw']:
            raw = f[f'vals_nod_var{self.names.index(name)+1}'][index]
            assert not np.any(np.ma.getmaskarray(raw)) and np.all(np.isfinite(raw)), name
            nodal[name] = np.asarray(raw)
        raw = f[self.pressure][index]
        assert not np.any(np.ma.getmaskarray(raw)) and np.all(np.isfinite(raw))
        pressure = np.asarray(raw)
        assert pressure.shape == (len(self.conn),)
        return (self.receipt, self.run, self.path, self.conn, self.points,
                nodal, {'pressure_cell': pressure}, float(self.times[index]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--states', nargs='+', type=int,
                        help='Default: every noninitial frame; negative indices count from the end.')
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    frames = SavedFrames(args.case)
    count = len(frames.times)
    selected = list(range(1, count)) if args.states is None else [v if v >= 0 else count+v for v in args.states]
    assert selected and len(set(selected)) == len(selected)
    assert all(1 <= v < count for v in selected)
    selected.sort()
    # Substitute only the reader; preserve the independently assembled inequality.
    context = dict(core.audit.__globals__, read=frames.read)
    audit = types.FunctionType(core.audit.__code__, context)
    assert audit.__code__.co_code == core.audit.__code__.co_code
    records = []
    bindings = dict(frames.bindings)
    try:
        for index in selected:
            frames.current = index
            result = audit(args.case, args.case, False, index-1, None)
            for path, digest in result.pop('bindings').items():
                if path in bindings:
                    assert bindings[path] == digest, path
                bindings[path] = digest
            result.update(state=index, previous_state=index-1)
            assert result['time'] == frames.times[index]
            assert result['old_time'] == frames.times[index-1]
            records.append(result)
            print(index, result['passed'], result['common_scaled_inactive_damage_l2'], flush=True)
            if not result['passed']:
                break
        complete = len(records) == len(selected)
        passed = complete and all(r['passed'] for r in records)
        frames.check_bindings()
        for path, digest in bindings.items():
            assert core.sha(path) == digest, path
        bindings[str(Path(__file__))] = core.sha(__file__)
        result = dict(scope=__doc__, case=args.case, passed=passed,
                      selected_states=selected, all_requested_states_audited=complete,
                      all_noninitial_saved_states_selected=(selected == list(range(1, count))),
                      original_damage_audit_bytecode_unchanged=True,
                      previous_accepted_state_used_without_interpolation=True,
                      initial_equilibrium_audited=False, full_coupled_acceptance_established=False,
                      records=records, bindings=bindings)
        output.write_text(json.dumps(result, indent=2)+'\n')
        print(output, passed, flush=True)
        assert passed, 'Preserve failed history evidence; do not relax the original gates.'
    finally:
        frames.dataset.close()


if __name__ == '__main__':
    main()
