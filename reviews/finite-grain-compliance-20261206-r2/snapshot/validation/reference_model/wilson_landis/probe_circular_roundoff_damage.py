"""Late-iteration directional tangent diagnostic from an immutable native state.

Use a separately qualified diagnostic app whose original constitutive and
kernel sources are byte identical to the source app. The source full-range
job remains live. Diagnostic termination is expected and verifies no physical
trajectory, phase balance, figure agreement or opening resolution.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants
from recover_late_jacobian_log import recover


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', required=True); parser.add_argument('--qualification', required=True)
    parser.add_argument('--cohort-manifest', required=True); parser.add_argument('--app', required=True)
    parser.add_argument('--name', required=True); parser.add_argument('--jacobian-number', type=int, default=9)
    parser.add_argument('--variables', nargs='+', default=['d'])
    parser.add_argument('--steps', nargs='+', type=float, default=[1e-5, 1e-7, 1e-9, 1e-11])
    args = parser.parse_args(); assert args.jacobian_number > 0
    assert set(args.variables) <= {'ux', 'uy', 'pw', 'pressure_cell', 'qx', 'qy', 'd', 'pressure_gauge', 'amplitudes', 'normal_reaction_w'}
    assert args.variables and all(v > 0 for v in args.steps)
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    E = Path('validation/evidence/reference-model'); qualification = E/(args.qualification+'.json')
    roundoff_path = E/'roundoff-bounded-direction-r1.json'
    roundoff = json.loads(roundoff_path.read_text()); assert roundoff['passed'] and roundoff['material_allowance_unchanged']
    for path, expected in roundoff['bindings'].items(): assert sha(path) == expected, path
    assert roundoff['material_roundoff_allowance'] == 32*2.220446049250313e-16
    assert roundoff['lower_bound'] == -roundoff['material_roundoff_allowance']
    assert roundoff['upper_bound'] == 1+roundoff['material_roundoff_allowance']
    checked = json.loads(qualification.read_text()); assert checked['passed'] and checked['library_sha256'] == roundoff['library_sha256']
    for path, digest in checked['bindings'].items():
        assert sha(path) == digest, path
    snapshot = Path(args.snapshot); saved = json.loads(snapshot.read_text())
    assert saved['source_execution_status'] == 'live_nonterminal'
    for item in saved['files'].values():
        assert sha(item['archived']) == item['sha256']
    app = Path(args.app).resolve(); library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    digest = sha(library); assert digest == checked['library_sha256']
    cohort_path = Path(args.cohort_manifest); cohort = json.loads(cohort_path.read_text())
    source_app = Path(cohort['source_app']); verified_sources = {}
    for path, expected in cohort['source_files_sha256'].items():
        source = Path(path); rel = source.relative_to(source_app)
        if rel.parts[0] in ['src', 'include'] and source.suffix in ['.C', '.h']:
            target = app.parent/rel; assert sha(source) == expected == sha(target), source
            verified_sources[str(target)] = expected
    assert verified_sources
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    base = Path('build/reference-model/wilson-landis')/args.name; out = E/(args.name+'.json')
    assert not runtime.exists() and not out.exists() and not base.with_suffix('.e').exists()
    runtime.mkdir(); original = Path(saved['input_snapshot']); text = original.read_text()
    old = '  type = FractureProblem\n'; assert text.count(old) == 1
    extra = ("  type = FractureBoundedLateJacobianProbeProblem\n"
        f"  probe_jacobian_number = {args.jacobian_number}\n"
        "  probe_bounded_variables = '"+("d" if "d" in args.variables else "")+"'\n"
        f"  probe_lower_bound = {roundoff['lower_bound']:.17g}\n"
        f"  probe_upper_bound = {roundoff['upper_bound']:.17g}\n"
        "  probe_variables = '"+' '.join(args.variables)+"'\n"
        "  probe_steps = '"+' '.join(map(str, args.steps))+"'\n"
        "  probe_row_blocks = true\n"
        "  probe_direction_output = "+str((runtime/'direction').resolve())+'\n')
    changed = text.replace(old, extra)
    assert '[Executioner]\n' in changed and '  num_steps = ' not in changed
    changed = changed.replace('[Executioner]\n', '[Executioner]\n  num_steps = '+str(saved['next_step'])+'\n')
    deck = runtime/'probe.i'; deck.write_text(changed)
    assert changed.replace(extra, old).replace('  num_steps = '+str(saved['next_step'])+'\n', '') == text
    shutil.copyfile(saved['field_snapshot'], base.with_suffix('.e'))
    assert sha(base.with_suffix('.e')) == sha(saved['field_snapshot'])
    wrapper = Path(__file__).with_name('exec_with_rank_log.py').resolve()
    rank_folder = runtime/'rank-logs'
    command = ['mpiexec', '--bind-to', 'none', '-n', '4', sys.executable,
        str(wrapper), str(rank_folder.resolve()), str(app), '--n-threads=1', '-i', str(deck),
        '--recover', saved['native_checkpoint_prefix'], 'Outputs/file_base='+str(base)]
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'); env.pop('LD_PRELOAD', None)
    observed = {}; log = runtime/(args.name+'.log')
    with log.open('x') as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, env=env)
        (runtime/'handle.json').write_text(json.dumps(dict(pid=child.pid, command=command), indent=2)+'\n')
        while child.poll() is None:
            for pid in descendants(child.pid):
                try:
                    proc = Path('/proc', str(pid)); paths = {v.split()[-1]
                        for v in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in v}
                    if not paths or str(pid) in observed:
                        continue
                    rank = [v.split(b'=', 1)[1] for v in (proc/'environ').read_bytes().split(b'\0')
                            if v.startswith(b'OMPI_COMM_WORLD_RANK=')]
                    observed[str(pid)] = dict(pid=pid,
                        birth_ticks=int((proc/'stat').read_text().rsplit(')', 1)[1].split()[19]),
                        rank=int(rank[0]) if rank else None, libraries={v: sha(v) for v in paths})
                    (runtime/'observed-ranks.json').write_text(json.dumps(observed, indent=2)+'\n')
                except (OSError, ValueError):
                    pass
            time.sleep(.1)
    (runtime/'terminal-process.json').write_text(json.dumps(dict(exit_code=child.returncode,
        observed_rank_processes=observed), indent=2)+'\n')
    rank_paths = sorted(rank_folder.glob('rank*.log'))
    rank_records = {p.name: recover(p.read_text()) for p in rank_paths}
    content = (rank_folder/'rank0.log').read_text()
    recovered = rank_records['rank0.log']
    unique = {(r['variable'], r['step']): r for r in recovered['actions']}
    blocks = {(r['column'], r['row'], r['step']): r for r in recovered['row_blocks']}
    expected = {(v, h) for v in args.variables for h in args.steps}
    complete_rows = not recovered['missing_row_blocks'] and len(blocks) == 10*len(expected)
    rank_reports_identical = all(all(record[key] == recovered[key] for key in
        ['actions', 'row_blocks', 'missing_row_blocks', 'completion_marker_present'])
        for record in rank_records.values())
    rank_triggers_as_expected = recovered['trigger_calls'] == [args.jacobian_number] and all(
        record['trigger_calls'] == [] for name, record in rank_records.items() if name != 'rank0.log')
    complete = child.returncode != 0 and 'JACOBIAN_ACTION_PROBE_COMPLETE' in content
    verified = {r['rank'] for r in observed.values()} == set(range(4)) and all(
        set(r['libraries'].values()) == {digest} for r in observed.values())
    paths = [roundoff_path, Path(__file__), wrapper, Path(__file__).with_name('recover_late_jacobian_log.py'),
        qualification, snapshot, cohort_path, original, deck, log, app, library,
        runtime/'observed-ranks.json', runtime/'terminal-process.json']+rank_paths
    paths += [Path(p) for p in verified_sources]
    paths += [Path(v['archived']) for v in saved['files'].values()]
    paths += list(runtime.glob('direction.*.csv'))
    paths += [base.with_suffix(ext) for ext in ['.e', '.csv'] if base.with_suffix(ext).exists()]
    out.write_text(json.dumps(dict(scope=__doc__, diagnostic_completed=complete,
        expected_nonzero_exit=True, exit_code=child.returncode, command=command,
        requested_jacobian_call=args.jacobian_number,
        observed_trigger_calls=sorted(set(map(int, re.findall(r'LATE_JACOBIAN_TRIGGER jacobian_call=(\d+)', content)))),
        variables=args.variables, steps=args.steps, rows=list(unique.values()), row_blocks=list(blocks.values()),
        complete_row_reports=complete_rows, rank_reports_identical=rank_reports_identical,
        rank_triggers_as_expected=rank_triggers_as_expected, bounded_variables=["d"] if "d" in args.variables else [],
        all_requested_actions_reported=set(unique)==expected,
        full_jacobian_certified=False, damage_probe_lower_bound=roundoff["lower_bound"],
        damage_probe_upper_bound=roundoff["upper_bound"], base_coefficients_clipped=False,
        all_ranks_library_verified=verified, observed_rank_processes=observed, library_sha256=digest,
        original_constitutive_and_kernel_sources_byte_identical=True,
        source_library_sha256=saved['source_library_sha256'], library_unchanged=sha(library)==digest,
        history_or_propagation_verified=False, bindings={str(p): sha(p) for p in paths}), indent=2)+'\n')
    print(out, complete, verified, flush=True)
    assert complete and verified and set(unique) == expected and complete_rows and rank_reports_identical and rank_triggers_as_expected


if __name__ == '__main__':
    main()
