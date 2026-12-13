"""Probe one original-library checkpoint with default and elided calculations.

Keep the source checkpoint, equations, variables and solver controls fixed.
This small control requires its own subsequent field and physics audits.
It grants no general cross-library restart permission.
"""
from pathlib import Path
import argparse
import copy
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

from netCDF4 import Dataset, chartostring
from recover_named_observable_history import crosscheck

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants

SOURCE = 'f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
DESTINATION = 'c9da357938612ff358132c3dc45de695a745f98daf73c3b662e35a6c8ddc1358'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked(path):
    record = json.loads(Path(path).read_text())
    for item, digest in record.get('bindings', {}).items():
        assert sha(item) == digest, item
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--source-audit', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    compatibility_path = evidence/'unused-fraction-gradient-historical-native-compatibility-r1.json'
    compatibility = checked(compatibility_path)
    assert compatibility['passed'] and compatibility['maximum_absolute_field_difference'] < 5e-11
    assert compatibility['original_checkpoint_library_sha256'] == SOURCE
    assert compatibility['destination_library_sha256'] == DESTINATION
    source_path = evidence/(args.source+'.json')
    run = checked(source_path)
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert run['library_sha256'] == SOURCE and run['parameters']['mpi_ranks'] == 1
    audit_path = evidence/(args.source_audit+'.json')
    audit = checked(audit_path)
    assert audit['passed'] and audit['case'] == args.source
    required = {'endpoint-damage', 'all-state-damage', 'sampled-domain', 'mass', 'work'}
    assert {row['stage'] for row in audit['stages']} == required
    for row in audit['stages']:
        gate = checked(row['receipt'])
        assert gate['passed'] and gate['case'] == args.source
    p = run['parameters']
    assert p['beta_s'] == 0 and p['water_bulk'] == 0 and p['printed_trace']
    assert p['grain_compliance_choice'] == 'explicit_zero'
    assert p['apparent_viscosity_geometry'] == 'source_Q1_vertex_reconstruction'
    old_app = Path(run['command'][run['command'].index('-i')-2]).resolve()
    new_app = Path('.agent-runtime/fraction-gradient-elision-cohort-r2/moose_app/four_phase_fracture-opt').resolve()
    assert sha(old_app.parent/'lib/libfour_phase_fracture-opt.so.0') == SOURCE
    assert sha(new_app.parent/'lib/libfour_phase_fracture-opt.so.0') == DESTINATION
    manifest_path = Path('provenance/native-unused-gradient-historical-source-map-20261207-r1.json')
    manifest = json.loads(manifest_path.read_text())
    assert set(manifest['modified_bindings'])-set(manifest['source_bindings']) == set(manifest['added_uninstantiated_objects'])
    assert set(manifest['added_uninstantiated_objects']) == {'include/preconditioners/VIReducedFieldSplitPreconditioner.h', 'src/preconditioners/VIReducedFieldSplitPreconditioner.C'}
    for relative in manifest['added_uninstantiated_objects']:
        assert sha(new_app.parent/relative) == manifest['modified_bindings'][relative]
    changed = []
    for relative, digest in manifest['source_bindings'].items():
        assert sha(old_app.parent/relative) == digest, relative
        assert sha(new_app.parent/relative) == manifest['modified_bindings'][relative], relative
        if digest != manifest['modified_bindings'][relative]:
            changed.append(relative)
    assert set(changed) == {'include/materials/ADReferenceDamageEnergy.h', 'src/materials/ADReferenceDamageEnergy.C'}
    parity_path = evidence/'unused-fraction-gradient-coupled-parity-r1.json'
    parity = checked(parity_path)
    assert parity['passed'] and parity['maximum_absolute_field_difference'] == 0
    original = Path(run['command'][run['command'].index('-i')+1])
    text = original.read_text()
    assert 'VIReducedFieldSplitPreconditioner' not in text, 'The added preconditioner must remain uninstantiated.'
    assert sha(original) == run['input_sha256']
    assert 'compute_fraction_gradients' not in text
    gradient = '    fraction_gradient_property = fracture_water_fraction_gradient\n'
    assert text.count(gradient) == 1
    assert text.count('    relative_volume_flux_form = true\n') >= 1
    assert text.count('    brinkman_shear = wilson_landis_flux_gradient\n') == 1
    source_field = Path('build/reference-model/wilson-landis')/(args.source+'.e')
    with Dataset(source_field) as f:
        inherited_times = f['time_whole'][:].tolist()
    assert abs(inherited_times[-1]-p['end']) < 1e-14
    cpdir = Path(str(source_field.with_suffix(''))+'_cp')
    checkpoints = sorted(cpdir.glob('*-mesh.cpa.gz'))
    assert checkpoints
    step = checkpoints[-1].name.split('-mesh')[0]
    assert int(step) == len(inherited_times)-1
    archive = Path('.archive')/(args.name+'-native-source')
    archive.mkdir(exist_ok=False)
    frozen = {}
    for source in sorted(cpdir.glob(step+'-*')):
        for file in source.rglob('*') if source.is_dir() else [source]:
            if not file.is_file():
                continue
            target = archive/file.relative_to(cpdir)
            target.parent.mkdir(parents=True, exist_ok=True)
            before = sha(file)
            shutil.copyfile(file, target)
            assert sha(file) == sha(target) == before
            frozen[str(target)] = before
    assert any('-mesh.cpa.gz' in path for path in frozen)
    checkpoint = (archive/step).resolve()
    receipts = []
    for label, app, disabled in [('original', old_app, False), ('default', new_app, False), ('disabled', new_app, True)]:
        name = args.name+'-'+label
        runtime = Path('.agent-runtime/reference-model/wilson-landis')/name
        base = Path('build/reference-model/wilson-landis')/name
        output = evidence/(name+'.json')
        assert not runtime.exists() and not base.with_suffix('.e').exists() and not output.exists()
        runtime.mkdir()
        new_end = p['end']+p['dt']
        adapted, count = re.subn(r'^  end_time = .*$', f'  end_time = {new_end:.17g}', text, flags=re.M)
        assert count == 1
        if disabled:
            adapted = adapted.replace(gradient, '')
            marker = '    type = ADReferenceDamageEnergy\n'
            assert adapted.count(marker) == 1
            adapted = adapted.replace(marker, marker+'    compute_fraction_gradients = false\n')
        deck = runtime/'flow.i'
        deck.write_text(adapted)
        shutil.copyfile(source_field, base.with_suffix('.e'))
        assert sha(base.with_suffix('.e')) == sha(source_field)
        source_csv = source_field.with_suffix('.csv')
        shutil.copyfile(source_csv, base.with_suffix('.csv'))
        assert sha(base.with_suffix('.csv')) == sha(source_csv)
        params = copy.deepcopy(p)
        params.update(name=name, app=str(app), end=new_end, comparison_end=new_end/p['time_scale'],
            native_recovery_from=args.source, native_recovery_inherited_frames=len(inherited_times),
            native_recovery_inherited_final_time=inherited_times[-1],
            native_checkpoint_files_sha256=frozen, native_source_receipt_sha256=sha(source_path),
            fraction_gradient_evaluation='disabled' if disabled else 'default',
            native_library_compatibility_probe=True, original_checkpoint_library_sha256=SOURCE,
            mpi_entrypoint_source=str(Path(__file__).resolve()), mpi_entrypoint_sha256=sha(__file__))
        control = runtime/'input-control.json'
        control.write_text(json.dumps(dict(parameters=params, source_input=str(original),
            source_input_sha256=sha(original), input_sha256=sha(deck),
            inherited_history_source=str(source_field), inherited_history_sha256=sha(source_field),
            checkpoint_files_sha256=frozen, source_audit=str(audit_path),
            only_input_changes='one more time step; optional unused gradient controls in disabled case'), indent=2)+'\n')
        command = ['mpiexec', '-n', '1', str(app), '--n-threads=1', '-i', str(deck),
            '--recover', str(checkpoint), 'Outputs/file_base='+str(base)]
        log = runtime/(name+'.log')
        observed = {}
        started = time.time()
        env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
        env.pop('LD_PRELOAD', None)
        with log.open('x') as stream:
            child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, env=env)
            (runtime/'handle.json').write_text(json.dumps(dict(pid=child.pid, command=command), indent=2)+'\n')
            while child.poll() is None:
                for pid in descendants(child.pid):
                    try:
                        proc = Path('/proc', str(pid))
                        libraries = {str(Path(line.split()[-1]).resolve()) for line in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in line}
                        if not libraries or str(pid) in observed:
                            continue
                        rank = int(next(value.split(b'=', 1)[1] for value in proc.joinpath('environ').read_bytes().split(b'\0') if value.startswith(b'OMPI_COMM_WORLD_RANK=')))
                        observed[str(pid)] = dict(rank=rank, birth_ticks=int(proc.joinpath('stat').read_text().rsplit(')',1)[1].split()[19]), libraries={path:sha(path) for path in libraries})
                    except (FileNotFoundError, ProcessLookupError):
                        pass
                time.sleep(.05)
        library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
        digest = sha(library)
        verified = {v['rank'] for v in observed.values()} == {0} and all(set(v['libraries'].values()) == {digest} for v in observed.values())
        with Dataset(base.with_suffix('.e')) as field:
            saved_times = field['time_whole'][:].tolist()
            names = list(chartostring(field['name_glo_var'][:]))
            values = field['vals_glo_var'][:]
            assert not __import__('numpy').ma.getmaskarray(values).any()
            history = [dict(time=float(t), **{key:float(value) for key,value in zip(names,row)}) for t,row in zip(saved_times,values)]
            csv_check = crosscheck(base.with_suffix('.csv').read_text(), __import__('numpy').asarray(saved_times), names, __import__('numpy').asarray(values))
        paths = [Path(__file__), source_path, audit_path, original, source_field, source_csv, manifest_path, parity_path, compatibility_path, deck, control, log, app, library, *map(Path, frozen)]
        paths += [base.with_suffix(suffix) for suffix in ['.e','.csv'] if base.with_suffix(suffix).exists()]
        record = dict(scope=__doc__, parameters=params, command=command, exit_code=child.returncode,
            history=history, native_history_reporting='Named actual Exodus globals; original native CSV remains unchanged and is crosschecked.', native_csv_crosscheck=csv_check, elapsed_seconds=time.time()-started, library_sha256=digest,
            library_unchanged=sha(library)==digest, input_sha256=sha(deck),
            observed_rank_processes=observed, all_ranks_library_verified=verified,
            native_compatibility_or_physics_accepted=False, bindings={str(path):sha(path) for path in paths})
        output.write_text(json.dumps(record, indent=2)+'\n')
        print(output, child.returncode, verified, flush=True)
        assert child.returncode == 0 and verified
        assert all(sha(path) == value for path,value in frozen.items())
        receipts.append(str(output))
    print('Execution controls finished; field and independent physics audits remain required.', receipts, flush=True)


if __name__ == '__main__':
    main()
