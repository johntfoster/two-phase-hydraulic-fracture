"""Freeze live solver observations without inferring scientific acceptance or speedup.

Reported timers cover only labeled completed events, not all wall time. One
preonly/LU linear update does not measure factorization cost or conditioning.
A negative-pore trial is rejected, not an accepted physical state.
"""
from pathlib import Path
import argparse
import csv
import io
import json
import re
import statistics
import time


def sha(path):
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def live(row):
    try:
        words = Path('/proc', str(row['pid']), 'stat').read_text().rsplit(')', 1)[1].split()
        return words[0] not in ['Z', 'X'] and int(words[19]) == row['birth_ticks']
    except FileNotFoundError:
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--observation', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model')
    R = Path('.agent-runtime/reference-model')
    observation_path = Path(args.observation)
    observation = json.loads(observation_path.read_text())
    owners = {row['name']:row for row in observation['owners']}
    cases = [dict(owner='KGD-fine-second-recovery-r1',
        root='wilson-landis/KGD-fine-second-recovery-to0p51002-r1',
        log='KGD-fine-second-recovery-to0p51002-r1.log', deck='flow.i',
        csv='wilson-landis/KGD-fine-second-recovery-to0p51002-r1.csv', inherited_frames=11),
        dict(owner='KGD-matched-mesh-through0p471434-r1',
        root='wilson-landis/KGD-coarse-fine-history-through0p471434-r1',
        log='raw.log', deck='flow.i',
        csv='wilson-landis/KGD-coarse-fine-history-through0p471434-r1-raw.csv', inherited_frames=1),
        dict(owner='moving-water-normal8-energy-globalized-r4',
        root='moving-water-normal8-energy-globalized-r4',
        log='moving-water-normal8-energy-globalized-r4.log', deck='prepare.i',
        csv='moving-water-normal8-energy-globalized-r4.csv', inherited_frames=1)]
    archive = Path('.archive')/(args.name+'-observations')
    output = E/(args.name+'.json')
    assert not archive.exists() and not output.exists()
    archive.mkdir()
    records = []
    paths = [Path(__file__), observation_path]
    for case in cases:
        owner = owners[case['owner']]
        ranks = owner['actual_MOOSE_ranks']
        assert owner['owner_verified_live'] and ranks and all(live(rank) for rank in ranks)
        for rank in ranks:
            for library,digest in rank['libraries'].items():
                assert sha(library) == digest
        snapshots = {}
        for key, source in [('log',R/case['root']/case['log']),
                            ('deck',R/case['root']/case['deck']), ('csv',B/case['csv'])]:
            data = source.read_bytes()
            if key != 'deck':
                data = data[:data.rfind(b'\n')+1]
            assert data and source.read_bytes().startswith(data)
            target = archive/source
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            snapshots[key] = target
            paths.append(target)
        text = re.sub(r'\x1b\[[0-9;]*m','',snapshots['log'].read_text())
        deck = snapshots['deck'].read_text()
        rows = list(csv.DictReader(io.StringIO(snapshots['csv'].read_text())))
        timings = {}
        for label in ['Computing Jacobian', 'Computing Residual',
                      'Finished Computing Residual', 'Computing User Objects']:
            values = [float(value) for value in re.findall(re.escape(label)+r'[^\n]*?\[\s*([0-9.]+) s\]',text)]
            timings[label] = dict(events=len(values), seconds=sum(values),
                median_seconds=statistics.median(values) if values else None)
        blocks = re.split(r'(?=^Time Step \d+,)',text,flags=re.M)
        steps = []
        for block in blocks:
            match = re.match(r'Time Step (\d+), time = ([0-9.eE+-]+), dt = ([0-9.eE+-]+)',block)
            if not match:
                continue
            residuals = [(int(i),float(value)) for i,value in re.findall(
                r'^\s*(\d+) Nonlinear \|R\| = ([0-9.eE+-]+)',block,re.M)]
            steps.append(dict(counter=int(match[1]), printed_time=float(match[2]),
                printed_dt=float(match[3]), converged='Solve Converged!' in block,
                nonlinear_residuals=residuals,
                completed_jacobian_events=len(re.findall(r'Computing Jacobian[^\n]*?\[\s*[0-9.]+ s\]',block)),
                printed_residual_reduction=(residuals[-1][1]/residuals[0][1] if residuals else None)))
        accepted = sum(step['converged'] for step in steps)
        assert len(rows) == case['inherited_frames'] + accepted, (case['owner'],len(rows),accepted)
        linear = [int(i) for i in re.findall(r'^\s*(\d+) Linear \|R\| = ',text,re.M)]
        static = []
        for old,new,work,length,cuts,fallback in re.findall(
            r'STATIC_ENERGY_STEP old=([0-9.eE+-]+) new=([0-9.eE+-]+) work=([0-9.eE+-]+) lambda=([0-9.eE+-]+) cuts=(\d+) fallback=(\d+)',text):
            static.append(dict(old=float(old),new=float(new),work=float(work),
                length=float(length),cuts=int(cuts),fallback=int(fallback)))
        variables = re.search(r'^\[Variables\]\n(.*?)^\[\]',deck,re.M|re.S)
        assert variables
        solved = re.findall(r'^  \[([^]]+)\]',variables[1],re.M)
        record = dict(owner=case['owner'], observed_live_rank_births=ranks,
            snapshots={key:str(value) for key,value in snapshots.items()}, solved_variables=solved,
            saved_rows=len(rows), last_saved_time=float(rows[-1]['time']),
            new_accepted_steps=accepted, steps=steps, completed_labeled_timers=timings,
            maximum_printed_linear_update=max(linear) if linear else None,
            rejected_residual_domain_trials=text.count('rejected residual-domain trial'),
            negative_pore_trial_messages=text.count('inadmissible pore volume'),
            accepted_static_search_updates=len(static), static_search_updates=static,
            summed_static_backtracking_cuts=sum(row['cuts'] for row in static),
            non_descent_accepted_static_updates=sum(row['work']>=0 for row in static),
            non_decreasing_accepted_static_updates=sum(row['new']>row['old'] for row in static),
            coupled_mass_or_opening_qualification_claimed=False,
            no_timing_or_iteration_scope_beyond_frozen_log=True)
        if static:
            record['static_merit_relative_decrease'] = 1-static[-1]['new']/static[0]['old']
        if case['owner']=='moving-water-normal8-energy-globalized-r4':
            assert solved == ['ux','uy','d']
            assert all(row['work']<0 and row['new']<=row['old'] for row in static)
            record['flow_pressure_saturation_splitting_cannot_change_this_solved_system'] = True
        assert all(live(rank) for rank in ranks)
        records.append(record)
    result = dict(scope=__doc__, observation_completed=True, records=records,
        physical_or_nonlinear_acceptance_changed=False, new_solve_started=False,
        linear_conditioning_or_factorization_cost_inferred=False,
        operator_splitting_speedup_or_failure_inferred=False,
        raw_negative_pore_trials_not_accepted_physical_states=True,
        full_KGD_validation=False, physical_opening_gate9_verified=False,
        observed_unix=time.time(),bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result,indent=2)+'\n')
    for row in records:
        print(row['owner'],'saved',row['saved_rows'],'new accepted',row['new_accepted_steps'],
              'max linear update',row['maximum_printed_linear_update'],
              'domain rejections',row['rejected_residual_domain_trials'],
              'static cuts',row['summed_static_backtracking_cuts'])
    print(output)


if __name__=='__main__':
    main()
