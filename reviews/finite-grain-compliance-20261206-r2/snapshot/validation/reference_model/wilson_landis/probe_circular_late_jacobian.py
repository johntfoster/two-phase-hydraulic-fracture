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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', required=True); parser.add_argument('--qualification', required=True)
    parser.add_argument('--cohort-manifest', required=True); parser.add_argument('--app', required=True)
    parser.add_argument('--name', required=True); parser.add_argument('--jacobian-number', type=int, default=9)
    parser.add_argument('--variables', nargs='+', default=['ux', 'uy', 'pw', 'pressure_cell', 'qx', 'qy'])
    parser.add_argument('--steps', nargs='+', type=float, default=[1e-5, 1e-7, 1e-9, 1e-11])
    args = parser.parse_args(); assert args.jacobian_number > 0
    assert set(args.variables) <= {'ux', 'uy', 'pw', 'pressure_cell', 'qx', 'qy'}
    assert args.variables and all(v > 0 for v in args.steps)
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    E = Path('validation/evidence/reference-model'); qualification = E/(args.qualification+'.json')
    checked = json.loads(qualification.read_text()); assert checked['passed']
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
    extra = ("  type = FractureLateJacobianProbeProblem\n"
        f"  probe_jacobian_number = {args.jacobian_number}\n"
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
    command = ['mpiexec', '--bind-to', 'none', '-n', '4', str(app), '--n-threads=1', '-i', str(deck),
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
                except (OSError, ValueError):
                    pass
            time.sleep(.1)
    content = log.read_text(); parsed = re.findall(
        r'JACOBIAN_ACTION variable=(\w+) step=(\S+) action_norm=(\S+) fd_norm=(\S+) error_norm=(\S+) relative_error=(\S+)', content)
    unique = {}
    for v,h,a,f,e,r in parsed:
        row = dict(variable=v, step=float(h), action_norm=float(a), fd_norm=float(f),
                   error_norm=float(e), relative_error=float(r)); key = (v, float(h))
        assert unique.setdefault(key, row) == row, 'Conflicting MPI diagnostic reports.'
    blocks = {}
    for c,r,h,a,e in re.findall(r'JACOBIAN_ROW column=(\w+) row=(\w+) step=(\S+) action_norm=(\S+) error_norm=(\S+)', content):
        row = dict(column=c, row=r, step=float(h), action_norm=float(a), error_norm=float(e))
        assert blocks.setdefault((c,r,float(h)), row) == row
    complete = child.returncode != 0 and 'JACOBIAN_ACTION_PROBE_COMPLETE' in content
    verified = {r['rank'] for r in observed.values()} == set(range(4)) and all(
        set(r['libraries'].values()) == {digest} for r in observed.values())
    paths = [Path(__file__), qualification, snapshot, cohort_path, original, deck, log, app, library]
    paths += [Path(p) for p in verified_sources]
    paths += [Path(v['archived']) for v in saved['files'].values()]
    paths += list(runtime.glob('direction.*.csv'))
    paths += [base.with_suffix(ext) for ext in ['.e', '.csv'] if base.with_suffix(ext).exists()]
    out.write_text(json.dumps(dict(scope=__doc__, diagnostic_completed=complete,
        expected_nonzero_exit=True, exit_code=child.returncode, command=command,
        requested_jacobian_call=args.jacobian_number,
        observed_trigger_calls=sorted(set(map(int, re.findall(r'LATE_JACOBIAN_TRIGGER jacobian_call=(\d+)', content)))),
        variables=args.variables, steps=args.steps, rows=list(unique.values()), row_blocks=list(blocks.values()),
        all_ranks_library_verified=verified, observed_rank_processes=observed, library_sha256=digest,
        original_constitutive_and_kernel_sources_byte_identical=True,
        source_library_sha256=saved['source_library_sha256'], library_unchanged=sha(library)==digest,
        history_or_propagation_verified=False, bindings={str(p): sha(p) for p in paths}), indent=2)+'\n')
    print(out, complete, verified, flush=True)
    assert complete and verified and len(unique) == len(args.variables)*len(args.steps)


if __name__ == '__main__':
    main()
