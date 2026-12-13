"""Read prescribed damage extrema directly from a recovered native solution.

Add final-only nodal postprocessors, perform zero new advances and compare
all original saved fields with the source endpoint. This distinguishes native
degree-of-freedom values from Exodus output without editing either state or
changing physical acceptance gates.
"""
from pathlib import Path
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import numpy as np
from netCDF4 import Dataset, chartostring
from compare_joint_startup_scales import checked, sha
from verify_unused_gradient_coupled_parity import read
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('source')
    a.add_argument('--name', required=True)
    a.add_argument('--cpus', type=int, nargs='+', required=True)
    a.add_argument('--nodeids', type=int, nargs='+', default=[])
    a = a.parse_args()
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    source = E/(a.source+'.json')
    run = checked(source)
    p = run['parameters']
    assert run['exit_code'] == 0 and run['all_ranks_library_verified'] and run['library_unchanged']
    assert p['mpi_ranks'] == len(a.cpus) == len(set(a.cpus))
    original = Path(run['command'][run['command'].index('-i')+1])
    assert sha(original) == run['input_sha256']
    old = original.read_text()
    pp = re.search(r'^\[Postprocessors\]\n.*?^\[\]\n', old, re.M|re.S)
    assert pp
    extra = ''.join('  [seed_native_'+kind+']\n    type = NodalExtremeValue\n'
        '    variable = d\n    boundary = starter\n    value_type = '+kind+
        '\n    execute_on = FINAL\n  []\n' for kind in ['min','max'])
    extra += ''.join('  [seed_native_node_'+str(node)+']\n    type = NodalVariableValue\n'
        '    variable = d\n    nodeid = '+str(node)+'\n    execute_on = FINAL\n  []\n' for node in a.nodeids)
    block = pp[0][:-3]+extra+'[]\n'
    text = old[:pp.start()]+block+old[pp.end():]
    outputs = re.search(r'^\[Outputs\]\n.*?^\[\]\n', text, re.M|re.S)
    assert outputs
    base_name = str(Path('build/reference-model/wilson-landis')/a.name)
    output_block = ('[Outputs]\n  csv = false\n  exodus = false\n  checkpoint = false\n'
        '  [native_probe]\n    type = Exodus\n    execute_on = FINAL\n'
        '    file_base = '+base_name+'\n  []\n[]\n')
    text = text[:outputs.start()]+output_block+text[outputs.end():]
    assert text.count('[Mesh]\n') == 1
    text = text.replace('[Mesh]\n', '[Mesh]\n  allow_renumbering = false\n')
    assert text.replace(block, pp[0]).replace(output_block, outputs[0]).replace('[Mesh]\n  allow_renumbering = false\n', '[Mesh]\n') == old
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/a.name
    base = B/a.name
    out = E/(a.name+'.json')
    assert not runtime.exists() and not out.exists() and not base.with_suffix('.e').exists()
    runtime.mkdir()
    deck = runtime/'flow.i'
    deck.write_text(text)
    left, field = read(a.source)
    assert left['time'][-1] == p['end']
    step = f'{len(left["time"])-1:04d}'
    cpdir = Path(str(field.with_suffix(''))+'_cp')
    groups = list(cpdir.glob(step+'-*'))
    assert {g.name for g in groups} == {step+'-mesh.cpa.gz',
        *[step+f'-restart-{rank}.rd' for rank in range(p['mpi_ranks'])]}
    archive = Path('.archive')/(a.name+'-native-source')
    archive.mkdir()
    frozen = {}
    for g in groups:
        for f in g.rglob('*') if g.is_dir() else [g]:
            if not f.is_file():
                continue
            q = archive/f.relative_to(cpdir)
            q.parent.mkdir(parents=True, exist_ok=True)
            h = sha(f)
            shutil.copyfile(f, q)
            assert sha(f) == sha(q) == h
            frozen[str(q)] = h
    app = Path(p['app']).resolve()
    lib = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(lib) == run['library_sha256']
    command = [str(Path(sys.prefix)/'bin/mpiexec'), '--bind-to', 'none', '-n', str(p['mpi_ranks']),
        str(app), '--n-threads=1', '-i', str(deck), '--recover', str((archive/step).resolve()),
        'Outputs/file_base='+str(base)]
    os.sched_setaffinity(0, set(a.cpus))
    log = runtime/(a.name+'.log')
    observed = {}
    started = time.time()
    with log.open('x') as stream:
        c = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
            env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
        (runtime/'handle.json').write_text(json.dumps(dict(pid=c.pid,
            birth_ticks=int(Path('/proc', str(c.pid), 'stat').read_text().rsplit(')', 1)[1].split()[19]),
            command=command), indent=2)+'\n')
        while c.poll() is None:
            for pid in descendants(c.pid):
                try:
                    proc = Path('/proc', str(pid))
                    libs = {v.split()[-1] for v in (proc/'maps').read_text().splitlines()
                        if 'libfour_phase_fracture-opt.so.' in v}
                    if not libs or str(pid) in observed:
                        continue
                    rank = int(next(v.split(b'=', 1)[1] for v in (proc/'environ').read_bytes().split(b'\0')
                        if v.startswith(b'OMPI_COMM_WORLD_RANK=')))
                    for task in (proc/'task').iterdir():
                        os.sched_setaffinity(int(task.name), {a.cpus[rank]})
                    observed[str(pid)] = dict(rank=rank, libraries={v:sha(v) for v in libs})
                    (runtime/'rank-observations.json').write_text(json.dumps(observed, indent=2)+'\n')
                except (OSError, StopIteration):
                    pass
            time.sleep(.1)
    verified = {r['rank'] for r in observed.values()} == set(range(p['mpi_ranks'])) and all(
        set(r['libraries'].values()) == {run['library_sha256']} for r in observed.values())
    paths = [Path(__file__), source, original, deck, field, app, lib, log, *map(Path, frozen)]
    result = dict(scope=__doc__, case=a.source, diagnostic_case=a.name, command=command,
        exit_code=c.returncode, all_ranks_library_verified=verified, elapsed_seconds=time.time()-started,
        diagnostic_completed=False, physical_acceptance_established=False)
    if c.returncode == 0 and base.with_suffix('.e').exists():
        # The diagnostic receipt is temporary only for the existing raw-field reader.
        with Dataset(base.with_suffix('.e')) as f:
            times = np.asarray(f['time_whole'][:])
            names = list(chartostring(f['name_glo_var'][:]))
            values = f['vals_glo_var'][-1]
            extrema = {k:float(values[names.index(k)]) for k in ['seed_native_min','seed_native_max', *['seed_native_node_'+str(node) for node in a.nodeids]]}
            nodal_names = list(chartostring(f['name_nod_var'][:]))
            error = {}
            np.testing.assert_array_equal(f['coordx'][:], left['points'][:,0])
            np.testing.assert_array_equal(f['coordy'][:], left['points'][:,1])
            for key, value in left['nodal'].items():
                other = f[f'vals_nod_var{nodal_names.index(key)+1}'][-1]
                error['nodal/'+key] = float(np.max(abs(np.ma.filled(other,0)-value[-1])))
            elem_names = list(chartostring(f['name_elem_var'][:]))
            for key, value in left['cell'].items():
                variable, block_id = key.split('@eb')
                other = f[f'vals_elem_var{elem_names.index(variable)+1}eb{block_id}'][-1]
                error['cell/'+key] = float(np.max(abs(np.ma.filled(other,0)-value[-1])))
        result.update(diagnostic_completed=True, native_seed_extrema=extrema,
            fixed_seed_exact_in_native_solution=extrema['seed_native_min'] == extrema['seed_native_max'] == 1.,
            zero_new_advances=bool(len(times) == 1 and times[-1] == left['time'][-1]),
            requested_owned_node_values_exact=all(extrema['seed_native_node_'+str(node)] == 1. for node in a.nodeids),
            maximum_absolute_field_differences=error,
            all_original_saved_fields_exactly_identical=all(v == 0 for v in error.values()))
        paths.append(base.with_suffix('.e'))
    result['bindings'] = {str(q):sha(q) for q in paths}
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out, result.get('native_seed_extrema'), flush=True)
    assert c.returncode == 0 and verified and result['diagnostic_completed']


if __name__ == '__main__':
    main()
