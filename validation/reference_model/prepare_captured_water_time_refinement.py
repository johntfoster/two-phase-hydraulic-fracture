"""Prepare timestep controls from qualified native state and accepted target times.

No nonlinear solve is launched. Physical work and event-time convergence remain
separate gates for every resulting trajectory.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import math
import re
from netCDF4 import Dataset
from accepted_history_snapshot import require_closed_history_data
from continue_audited_compliant_water import restart_input


def refine(times, focus, factor):
    assert len(times) > 1 and all(math.isfinite(t) for t in times)
    assert all(b > a for a, b in zip(times[:-1], times[1:]))
    assert isinstance(factor, int) and factor > 0
    assert 0 <= focus < len(times)-1
    result = list(times[:focus+1])
    for left, right in zip(times[focus:-1], times[focus+1:]):
        result.extend(left+(right-left)*j/factor for j in range(1, factor))
        result.append(right)
    assert set(times).issubset(result)
    assert all(b > a for a, b in zip(result[:-1], result[1:]))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--qualification', required=True)
    parser.add_argument('--targets', required=True)
    parser.add_argument('--focus-time', type=float, required=True)
    parser.add_argument('--end-time', type=float, required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    sha = lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    paths = [Path(__file__), Path(__file__).with_name('continue_audited_compliant_water.py'),
             Path(__file__).with_name('accepted_history_snapshot.py')]
    def read(name):
        path = E/(name+'.json'); data = json.loads(path.read_text()); paths.append(path)
        for p,h in data['bindings'].items(): assert sha(p) == h, p
        return data
    qualified = read(args.qualification)
    assert qualified['passed'] and qualified['native_state_and_tested_overlap_qualified']
    capture = qualified['capture_case']; source = read(capture)
    native = read(capture+'-native-checkpoint'); target = read(args.targets)
    assert require_closed_history_data(source) and require_closed_history_data(target)
    assert target['accepted_history_snapshot']
    assert target['parameters']['snapshot_source_case'] == native['source_case']
    assert source['input_sha256'] == target['input_sha256']
    assert source['library_sha256'] == target['library_sha256'] == qualified['library_sha256']
    p = source['parameters']
    assert p['gas'] == 0 and p['grain_compliance_choice'] == 'physical'
    assert p['beta_s'] == p['material']['beta_s'] == 1/p['material']['K_s']
    library = Path(p['app']).resolve().parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library) == qualified['library_sha256']
    original = Path('.agent-runtime/reference-model')/capture/'flow.i'
    assert sha(original) == source['input_sha256']
    field = Path('build/reference-model')/(args.targets+'.e')
    with Dataset(field) as data: all_times = [float(t) for t in data['time_whole'][:]]
    def index(value):
        matches = [i for i,t in enumerate(all_times) if abs(t-value) < 1e-12]
        assert len(matches) == 1, 'A requested stage must be an actual accepted target.'
        return matches[0]
    start = qualified['qualified_time']
    first, last = index(start), index(args.end_time)
    assert last > first
    targets = all_times[first:last+1]
    assert abs(targets[0]-native['expected_initial_time']) < 1e-12
    targets[0] = native['expected_initial_time']
    focus = index(args.focus_time)-first
    assert 0 <= focus < len(targets)-1
    base = restart_input(original.read_text(),native['checkpoint_mesh'],native['checkpoint_base'],
                         targets[0],targets[-1],'native_restart_from' in p)
    assert '[TimeStepper]' not in base
    match = re.search(r'^  dtmin = (\S+)$',base,re.M); assert match
    old_dtmin = float(match[1]); assert old_dtmin > 0
    folder = Path('.agent-runtime/reference-model')/args.name; folder.mkdir(exist_ok=False)
    controls = []
    for factor in [1,2,4]:
        sequence = refine(targets,focus,factor)
        stepper = "  [TimeStepper]\n    type = TimeSequenceStepper\n    time_sequence = '"+' '.join(f'{t:.17g}' for t in sequence)+"'\n  []\n"
        text = base.replace('[Executioner]\n','[Executioner]\n'+stepper)
        text,count = re.subn(r'^  dtmin = .*$',f'  dtmin = {old_dtmin/factor:.17g}',text,flags=re.M)
        assert count == 1
        undo = text.replace(stepper,'')
        undo = re.sub(r'^  dtmin = .*$',match[0],undo,flags=re.M)
        assert undo == base, 'Only timestep sequence and proportional cutback floor may change.'
        assert min(b-a for a,b in zip(sequence[:-1],sequence[1:])) >= old_dtmin/factor-1e-13
        deck = folder/f'factor{factor}.i'; deck.write_text(text); paths.append(deck)
        params = copy.deepcopy(p)
        params.update(start_time=targets[0],end=targets[-1],native_restart_from=capture,
                      native_checkpoint_base=native['checkpoint_base'],native_checkpoint_output=True)
        controls.append(dict(factor=factor,deck=str(deck),intervals=len(sequence)-1,
            accepted_target_times_retained=True,exact_baseline_time_grid=factor==1,
            dtmin=old_dtmin/factor,time_sequence=sequence,parameters=params))
    # Controls check nonuniform and cutback-sized accepted intervals as well.
    fixture = [20.,20.05,20.05625,20.0578125]
    assert refine(fixture,1,1) == fixture
    assert len(refine(fixture,1,4)) == 10
    rejected = []
    for label,times,i,factor in [('repeated_time',[0.,0.],0,2),('reversed_time',[1.,0.],0,2),
                               ('nonfinite_time',[0.,math.nan],0,2),('focus_at_end',[0.,1.],1,2)]:
        try: refine(times,i,factor)
        except AssertionError: rejected.append(label)
        else: raise AssertionError('Invalid target grid accepted: '+label)
    paths.extend([library,original,field])
    result = dict(scope=__doc__,passed_input_plan=True,qualification=args.qualification,
        captured_state=capture,target_history=args.targets,focus_time=targets[focus],
        start_time=targets[0],end_time=targets[-1],controls=controls,
        source_physics_mesh_loads_and_solver_tolerances_unchanged=True,
        negative_grid_controls_rejected=rejected,nonlinear_solve_launched=False,
        event_time_convergence_verified=False,physical_propagation_accepted=False,
        target_history_used_only_for_time_grid=True,
        bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result,indent=2)+'\n'); print(output)


if __name__ == '__main__':
    main()
