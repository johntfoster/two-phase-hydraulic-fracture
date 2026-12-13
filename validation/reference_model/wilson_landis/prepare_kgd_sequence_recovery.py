"""Freeze an audited sequence chunk and increase only its global step limit."""
from pathlib import Path
import argparse
import json
import re
import shutil

import numpy as np
from netCDF4 import Dataset

from prepare_kgd_extent_loading_r2 import checked, sha
from kgd_actual_mesh_metadata import measured_metadata, dependencies


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--steps', type=int, required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    source_path = evidence/(args.source+'.json')
    source = checked(source_path)
    assert source['exit_code'] == 0 and source['all_ranks_library_verified']
    assert source['library_unchanged'] and source['exact_prescribed_history_verified']
    audit_path = evidence/(args.source+'-constraint-audits-r3-execution.json')
    audit = checked(audit_path)
    assert audit['passed'] and audit['case'] == args.source
    assert {r['label'] for r in audit['stages']} == {
        'common-damage', 'damage-history', 'mass', 'admissibility', 'work', 'matrix-storage'}
    gate_paths = []
    for row in audit['stages']:
        path = Path(row['receipt'])
        gate = checked(path)
        assert gate['passed'] and gate['case'] == args.source and row['exit_code'] == 0
        gate_paths.append(path)
    p = dict(source['parameters'])
    assert p['mpi_ranks'] == 1
    assert p['expected_accepted_steps'] < args.steps < len(p['prescribed_time_sequence'])
    fields = Path('build/reference-model/wilson-landis')/(args.source+'.e')
    with Dataset(fields) as data:
        times = np.asarray(data['time_whole'][:], float)
    np.testing.assert_array_equal(times, p['prescribed_time_sequence'][:len(times)])
    assert len(times) == p['expected_accepted_steps']+1
    original = Path(source['command'][source['command'].index('-i')+1])
    before = original.read_text()
    text, count = re.subn(r'^  num_steps = .*$', '  num_steps = '+str(args.steps),
                         before, flags=re.M)
    assert count == 1
    assert re.sub(r'^  num_steps = .*$', '', text, flags=re.M) == re.sub(
        r'^  num_steps = .*$', '', before, flags=re.M)
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    runtime.mkdir(exist_ok=False)
    deck = runtime/'flow.i'
    deck.write_text(text)
    cpdir = Path(str(fields.with_suffix(''))+'_cp')
    step = f'{len(times)-1:04d}'
    groups = list(cpdir.glob(step+'-*'))
    assert {g.name for g in groups} == {step+'-mesh.cpa.gz', step+'-restart-0.rd'}
    archive = Path('.archive')/(args.name+'-native-source')
    archive.mkdir(exist_ok=False)
    frozen = []
    for group in groups:
        assert group.is_dir()
        for item in group.rglob('*'):
            if item.is_file():
                digest = sha(item)
                target = archive/item.relative_to(cpdir)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(item, target)
                assert sha(target) == digest == sha(item)
                frozen.append(target)
    assert frozen
    base = Path('build/reference-model/wilson-landis')/args.name
    for suffix in ['.e', '.csv']:
        target = base.with_suffix(suffix)
        assert not target.exists()
        shutil.copyfile(fields.with_suffix(suffix), target)
        assert sha(target) == sha(fields.with_suffix(suffix))
    p.update(name=args.name, expected_accepted_steps=args.steps,
             end=p['prescribed_time_sequence'][args.steps], native_recovery_used=True,
             native_recovery_from=args.source, native_recovery_inherited_frames=len(times),
             native_recovery_inherited_final_time=float(times[-1]))
    metadata = measured_metadata(p, Path('build/reference-model/wilson-landis')/
                                 (p['prepared_case']+'.e'))
    paths = [Path(__file__), *dependencies(), source_path, audit_path, *gate_paths,
             original, fields, fields.with_suffix('.csv'), deck, *frozen]
    result = dict(scope=__doc__, parameters=p, measured_mesh_metadata=metadata,
                  input_only_verified=True, exact_time_history_required=True,
                  native_checkpoint=str((archive/step).resolve()),
                  inherited_source_fields=str(fields), source_execution=args.source,
                  deck=str(deck), only_input_change='num_steps',
                  bindings={str(path):sha(path) for path in paths})
    output = evidence/(args.name+'-input.json')
    assert not output.exists()
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
