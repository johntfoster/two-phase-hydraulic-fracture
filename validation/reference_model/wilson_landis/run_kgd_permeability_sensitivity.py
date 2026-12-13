"""Run a fresh single-water permeability control from the same prepared crack.

Change only permeability and the requested observation endpoint in a frozen
input. Retain the finite solid, storage, physical viscosity, source, published
correction, initial fields, solver and nonlinear tolerances. This is a mobility
sensitivity, not a reproduction of every published Figure 6 parameter.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import os
import re
import resource
import sys
import shutil

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mpi_case_runner


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture')
    parser.add_argument('--name', required=True)
    parser.add_argument('--factor', type=float, required=True)
    parser.add_argument('--end', type=float, required=True, help='Native nondimensional time')
    parser.add_argument('--input-only', action='store_true')
    parser.add_argument('--cpu', type=int, default=4)
    a = parser.parse_args()
    assert 0 < a.factor < 1 and a.end > 0
    E = Path('validation/evidence/reference-model')
    source = E / (a.capture + '.json')
    c = json.loads(source.read_text())
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert c['passed'] and c['source_running_at_capture']
    for path, digest in c['bindings'].items():
        assert sha(path) == digest, path
    p = copy.deepcopy(c['parameters'])
    assert p['beta_s'] == 0 and p['water_bulk'] == 0 and p['regime'] == 'toughness'
    assert a.end <= p['end'] and a.end >= p['initial_dt']
    original = Path(c['packet']).parent / 'source-input.i'
    text = original.read_text()
    old_k, new_k = p['permeability'], p['permeability'] * a.factor
    match = re.findall(r'^    permeability = (.+)$', text, flags=re.M)
    assert len(match) == 1 and float(match[0]) == old_k
    text, count = re.subn(r'^    permeability = .+$', f'    permeability = {new_k!r}', text, flags=re.M)
    assert count == 1
    text, count = re.subn(r'^  end_time = .+$', f'  end_time = {a.end!r}', text, flags=re.M)
    assert count == 1
    restored = re.sub(r'^    permeability = .+$', f'    permeability = {match[0]}', text, flags=re.M)
    old_end = re.search(r'^  end_time = .+$', original.read_text(), re.M).group()
    restored = re.sub(r'^  end_time = .+$', old_end, restored, flags=re.M)
    assert restored == original.read_text()
    runtime = Path('.agent-runtime/reference-model/wilson-landis') / a.name
    base = Path('build/reference-model/wilson-landis') / a.name
    assert not runtime.exists() and not base.with_suffix('.e').exists() and not (E/(a.name+'.json')).exists()
    runtime.mkdir()
    deck = runtime / 'flow.i'
    deck.write_text(text)
    old_end_value = p['end']
    p.update(name=a.name, permeability=new_k, comparison_permeability=new_k/p['opening_scale']**3,
             end=a.end, comparison_end=a.end/p['time_scale'], mpi_ranks=1,
             permeability_sensitivity_source=c['source_case'], permeability_factor=a.factor,
             source_endpoint=old_end_value, only_physical_parameter_changed='permeability',
             native_recovery_used=False, initialization='fresh inventories from the identical zero-pressure preparation')
    app = Path(p['app']).resolve()
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library) == c['source_worker_witnesses_before_and_after']['workers'][0]['library_sha256']
    prep = E / (p['prepared_case'] + '.json')
    prepared = json.loads(prep.read_text())
    assert prepared['exit_code'] == 0 and prepared['library_sha256'] == sha(library)
    field = Path('build/reference-model/wilson-landis') / (p['prepared_case'] + '.e')
    assert sha(field) == p['prepared_exodus_sha256'] == prepared['bindings'][str(field)]
    paths = [Path(__file__), source, original, deck, prep, field, library]
    manifest = runtime / 'input-control.json'
    manifest.write_text(json.dumps(dict(scope=__doc__, parameters=p, input_sha256=sha(deck),
        source_input=str(original), restored_input_identical=True, source_permeability=old_k,
        application_executed=False if a.input_only else 'see execution receipt',
        bindings={str(path): sha(path) for path in paths}), indent=2) + '\n')
    if a.input_only:
        print(manifest, flush=True)
        return
    assert shutil.disk_usage('.').free > 2 * 1024**3
    resource.setrlimit(resource.RLIMIT_AS, (12 * 1024**3, 12 * 1024**3))
    os.sched_setaffinity(0, {a.cpu})
    mpi_case_runner.RANKS = 1
    p.update(physical_case_manifest=str(manifest), mpi_entrypoint_source=str(Path(__file__).resolve()),
             mpi_entrypoint_sha256=sha(__file__), app=str(app))
    mpi_case_runner.run(app, deck, base, runtime, a.name, p)


if __name__ == '__main__':
    main()
