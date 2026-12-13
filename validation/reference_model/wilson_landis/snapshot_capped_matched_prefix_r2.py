"""Preserve a terminal wall-capped matched KGD prefix without restarting it.

Support both explicit future times and the verified loaded-partial-history
schedule. Never snapshot a live raw launcher or rank. This preservation step
qualifies neither physical history nor the saved endpoint; native closure and
the six physical audits remain mandatory before further propagation.
"""
from pathlib import Path
import argparse
import csv
import json
import re
import shutil
import time
import numpy as np
from netCDF4 import Dataset
from verify_kgd_bracket_prefix import checked, sha


def live(handle):
    try:
        row = Path('/proc',str(handle['pid']),'stat').read_text().rsplit(')',1)[1].split()
        return row[0] not in ['Z','X'] and int(row[19]) == handle['birth_ticks']
    except FileNotFoundError:
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case',required=True)
    parser.add_argument('--name',required=True)
    parser.add_argument('--archive',required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    root = Path('.agent-runtime/reference-model/wilson-landis')/args.case
    handle_path = root/'raw-handle.json'
    handle = json.loads(handle_path.read_text())
    if live(handle):
        raise RuntimeError('Raw launcher is still live; no snapshot or restart is permitted.')
    report_path = E/(args.case+'.json')
    run = checked(report_path)
    assert not run['passed']
    rawrun = run['runs'][-1]
    assert rawrun['label']=='raw' and rawrun['resource_guard']=='declared wall limit'
    assert rawrun['exit_code'] != 0 and rawrun['all_ranks_library_verified']
    for pid,record in rawrun['observed_rank_processes'].items():
        assert not live(dict(pid=int(pid),birth_ticks=record['birth_ticks'])),pid
    plan_path = E/(args.case+'-plan.json')
    plan = checked(plan_path)
    source_path = E/(plan['source_case']+'.json')
    source = checked(source_path)
    assert source['exit_code']==0 and source['exact_prescribed_history_verified']
    raw = B/(args.case+'-raw.e')
    source_field = B/(plan['source_case']+'.e')
    with Dataset(raw) as field:
        times = np.asarray(field['time_whole'][:],float)
    with Dataset(source_field) as field:
        inherited = np.asarray(field['time_whole'][:],float)
    assert len(times)>1 and np.all(np.diff(times)>0)
    paths = [report_path,plan_path,raw,raw.with_suffix('.csv'),root/'raw.log',root/'flow.i',handle_path]
    if 'partial_history_schedule_proof' in plan:
        schedule_path = Path(plan['partial_history_schedule_proof'])
        schedule = checked(schedule_path)
        assert schedule['passed'] and schedule['coarse_source_case']==plan['source_case']
        expected = np.asarray(schedule['expected_physical_times'],float)
        np.testing.assert_array_equal(inherited,expected[:len(inherited)])
        expected_raw = expected[len(inherited)-1:]
        schedule_kind = 'verified partial-history schedule'
        paths.append(schedule_path)
    else:
        expected_raw = np.asarray([inherited[-1],*plan['prescribed_future_physical_times']],float)
        schedule_kind = 'explicit future physical times'
    np.testing.assert_array_equal(times,expected_raw[:len(times)])
    assert len(times)<len(expected_raw), 'The requested endpoint is complete; use its normal qualification path.'
    text = re.sub(r'\x1b\[[0-9;]*m','',(root/'raw.log').read_text())
    blocks = re.split(r'(?=^Time Step \d+,)',text,flags=re.M)
    accepted = [block for block in blocks if block.startswith('Time Step ') and 'Solve Converged!' in block]
    assert len(accepted)==len(times)-1
    counters = [int(re.match(r'Time Step (\d+),',block)[1]) for block in accepted]
    assert counters == list(range(1,len(times)))
    deck = (root/'flow.i').read_text()
    absolute = re.findall(r'^  nl_abs_tol = ([0-9.eE+-]+)$',deck,re.M)
    assert len(absolute)==1
    residual = re.findall(r'^\s*(\d+) Nonlinear \|R\| = ([0-9.eE+-]+)',accepted[-1],re.M)
    assert residual and float(residual[-1][1])<float(absolute[0])
    rows = list(csv.DictReader(raw.with_suffix('.csv').open()))
    assert len(rows)==len(times)
    np.testing.assert_allclose([float(row['time']) for row in rows],times,rtol=0,atol=1e-8)
    counter = f'{counters[-1]:04d}'
    native = B/(args.case+'-raw_cp')/counter
    ranks = source['parameters']['mpi_ranks']
    groups = list(native.parent.glob(counter+'-*'))
    assert {group.name for group in groups} == {counter+'-mesh.cpa.gz',
        *[counter+f'-restart-{rank}.rd' for rank in range(ranks)]}
    files = [path for group in groups for path in ([group] if group.is_file() else group.rglob('*')) if path.is_file()]
    assert files
    paths.extend(files)
    output = E/(args.name+'.json')
    archive = Path(args.archive)
    assert archive.is_relative_to(Path('.archive')) and not archive.exists() and not output.exists()
    archive.mkdir()
    copies = []
    for path in paths:
        target = archive/path
        target.parent.mkdir(parents=True,exist_ok=True)
        digest = sha(path)
        shutil.copy2(path,target)
        assert sha(path)==sha(target)==digest
        copies.append(dict(source=str(path),archived=str(target),sha256=digest))
    assert not live(handle)
    bindings = [Path(__file__),report_path,plan_path,source_path,source_field,*[Path(row['archived']) for row in copies]]
    result = dict(scope=__doc__,snapshot_integrity_verified=True,observed_unix=time.time(),
        source_case=args.case,original_application_exit_code=rawrun['exit_code'],
        terminal_reason='declared wall limit',all_former_MPI_workers_terminal=True,
        raw_launcher_terminal=True,source_case_request_completed=False,
        accepted_raw_states=len(times),accepted_raw_physical_times=times.tolist(),
        inherited_complete_history_states=len(inherited),
        combined_analysis_states_if_assembled=len(inherited)+len(times)-1,
        native_checkpoint_counter=counter,archived_native_checkpoint=str((archive/native).resolve()),
        last_normalized_volume=float(times[-1]/source['parameters']['time_scale']),
        actual_Newton_updates=int(residual[-1][0]),final_projected_residual=float(residual[-1][1]),
        physical_history_qualified=False,native_closure_and_full_audits_still_required=True,
        expected_schedule_kind=schedule_kind,
        remaining_future_physical_times=expected_raw[len(times):].tolist(),
        existing_accepted_steps_must_not_be_rerun=True,preserved_files=copies,
        bindings={str(path):sha(path) for path in bindings})
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output,'states',len(times),'native',counter)


if __name__=='__main__':
    main()
