"""Decode a converted checkpoint using the canonical app and ordinary predictor.

Compare actual native solution fields, masks and scalar unknowns exactly.
Report re-evaluated postprocessors separately. No copied output is used as
the decoded state, and no physical history qualification follows from replay.
"""
from pathlib import Path
import argparse
import json
import os
import re
import subprocess
import sys
import time

import numpy as np
from replay_kgd_bracket_native import render
from verify_kgd_bracket_prefix import checked, sha
from verify_unused_gradient_coupled_parity import read
from compare_joint_startup_scales import section
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--name', required=True)
    parser.add_argument('--cpus', type=int, nargs='+', required=True)
    parser.add_argument('--app', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    source = evidence/(args.case+'.json')
    run = checked(source)
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert len(args.cpus) == len(set(args.cpus)) == run['parameters']['mpi_ranks']
    left, field_path = read(args.case)
    checkpoint = Path(run['native_checkpoint_path'])
    checkpoint=checkpoint.resolve()
    groups = list(checkpoint.parent.glob(checkpoint.name+'-*'))
    assert len(groups) == 1+len(args.cpus)
    native_files = [p for group in groups for p in group.rglob('*') if p.is_file()]
    assert native_files
    # Newly produced native outputs are bound here, then compared with the
    # independently audited saved fields by actual zero-advance decoding.
    frozen = {str(p): sha(p) for p in native_files}
    original = Path(run['command'][run['command'].index('-i')+1])
    end = float(left['time'][-1])
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    runtime.mkdir(exist_ok=False)
    base = Path('build/reference-model/wilson-landis')/args.name
    output = evidence/(args.name+'.json')
    assert not output.exists() and not base.with_suffix('.e').exists()
    deck = runtime/'flow.i'
    text = render(original.read_text(), end, base)
    assert 'type = KGDSavedStatePredictor' in text
    text = text.replace('type = KGDSavedStatePredictor', 'type = SimplePredictor')
    text = re.sub(r'^    source_(?:exodus|timestep) = .*\n', '', text, flags=re.M)
    for title in ['Materials', 'Kernels', 'DGKernels', 'BCs', 'Bounds', 'ScalarKernels', 'DiracKernels', 'UserObjects', 'Dampers']:
        assert section(text, title) == section(original.read_text(), title), title
    deck.write_text(text)
    app = Path(args.app).resolve()
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    target_library_sha256 = sha(library)
    launcher = Path(sys.prefix)/'bin/mpiexec'
    command = [str(launcher), '--bind-to', 'none', '-n', str(len(args.cpus)), str(app),
               '--n-threads=1', '-i', str(deck), '--recover', str(checkpoint),
               'Outputs/file_base='+str(base)]
    os.sched_setaffinity(0, set(args.cpus))
    log = runtime/(args.name+'.log')
    started = time.time()
    observed, guard = {}, None
    with log.open('x') as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
            env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
        while child.poll() is None:
            for pid in descendants(child.pid):
                try:
                    proc = Path('/proc', str(pid))
                    libraries = {line.split()[-1] for line in (proc/'maps').read_text().splitlines()
                                 if 'libfour_phase_fracture-opt.so.' in line}
                    if not libraries or str(pid) in observed:
                        continue
                    rank = int(next(v.split(b'=', 1)[1] for v in (proc/'environ').read_bytes().split(b'\0')
                                    if v.startswith(b'OMPI_COMM_WORLD_RANK=')))
                    for task in (proc/'task').iterdir():
                        os.sched_setaffinity(int(task.name), {args.cpus[rank]})
                    observed[str(pid)] = dict(rank=rank, libraries={p: sha(p) for p in libraries})
                except (OSError, StopIteration):
                    pass
            if 'Time Step ' in log.read_text() or time.time()-started > 300:
                guard = 'Unexpected advance or declared 300 s readback cap'
                child.terminate()
                child.wait(timeout=30)
                break
            time.sleep(.05)
    verified = {v['rank'] for v in observed.values()} == set(range(len(args.cpus))) and all(
        set(v['libraries'].values()) == {target_library_sha256} for v in observed.values())
    result = dict(scope=__doc__, case=args.case, command=command, exit_code=child.returncode,
                  all_ranks_library_verified=verified, resource_guard=guard,
                  source_library_sha256=run['library_sha256'],
                  target_library_sha256=target_library_sha256,
                  saved_guess_replaced_by_SimplePredictor=True,
                  exact_native_replay_verified=False, physical_history_qualified=False)
    paths = [Path(__file__), source, original, deck, field_path, log, *native_files,
             Path('validation/reference_model/wilson_landis/replay_kgd_bracket_native.py'), app, library]
    if child.returncode == 0 and base.with_suffix('.e').exists():
        right, decoded = read(args.name)
        paths.append(decoded)
        assert len(right['time']) == 1 and right['time'][0] == end
        np.testing.assert_array_equal(left['points'], right['points'])
        for key in left['conn']:
            np.testing.assert_array_equal(left['conn'][key], right['conn'][key])
        errors = {}
        for group in ['nodal', 'cell']:
            assert set(left[group]) == set(right[group])
            for key in left[group]:
                errors[group+'/'+key] = float(np.max(abs(left[group][key][-1]-right[group][key][0])))
        assert set(left['masks']) == set(right['masks'])
        for key in left['masks']:
            np.testing.assert_array_equal(left['masks'][key][-1], right['masks'][key][0])
        scalar_names = []
        for match in re.finditer(r'^  \[([^]]+)\]\n(.*?)^  \[\]\n', section(original.read_text(), 'Variables'), re.M|re.S):
            if 'family = SCALAR' in match[2]:
                scalar_names += [key for key in left['glob'] if key == match[1] or re.fullmatch(re.escape(match[1])+r'_\d+', key)]
        assert scalar_names and set(left['glob']) == set(right['glob'])
        for key in scalar_names:
            errors['scalar/'+key] = float(abs(left['glob'][key][-1]-right['glob'][key][0]))
        result.update(solution_field_differences=errors, scalar_solution_names=scalar_names,
            postprocessor_differences={key: float(abs(left['glob'][key][-1]-right['glob'][key][0]))
                                      for key in left['glob'] if key not in scalar_names},
            exact_native_replay_verified=verified and all(value == 0 for value in errors.values()))
    assert all(sha(p) == digest for p, digest in frozen.items())
    result['bindings'] = {str(p): sha(p) for p in paths}
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['exact_native_replay_verified'], flush=True)
    assert result['exact_native_replay_verified']


if __name__ == '__main__':
    main()
