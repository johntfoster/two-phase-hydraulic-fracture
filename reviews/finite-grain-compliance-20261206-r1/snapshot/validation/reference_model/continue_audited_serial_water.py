"""Adopt an independently audited serial checkpoint family for native loading.

Require the checkpoint-on/off pair, identical inputs except checkpoint output,
exact prepared-field transfer, and independent source mass/domain/work gates.
The earlier four-rank comparison remains failed. A new serial trajectory keeps
the same material and solver input; only native initialization and end time
change. Its own initial transfer and coupled-history checks remain required.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json

import mpi_case_runner
from continue_audited_compliant_water import restart_input


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source'); parser.add_argument('--reference', required=True)
    parser.add_argument('--name', required=True); parser.add_argument('--end', type=float, required=True)
    for kind in ['overlap', 'input-control', 'transfer', 'mass', 'admissibility', 'mechanical', 'fluid']:
        parser.add_argument('--'+kind+'-gate', required=True)
    parser.add_argument('--input-only', action='store_true')
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    source = E/(args.source+'.json'); reference = E/(args.reference+'.json')
    run = json.loads(source.read_text()); baseline = json.loads(reference.read_text())
    for record in [run, baseline]:
        assert record['exit_code'] == 0 and record['all_ranks_library_verified']
        p = record['parameters']; assert p['mpi_ranks'] == 1 and p['gas'] == 0
        assert p['material_interface'] == 'one_solid_s_g_w'
        assert p['grain_compliance_choice'] == 'physical'
        assert p['beta_s'] == p['material']['beta_s'] == 1/p['material']['K_s']
        assert p['rank_control_diagnostic_only'] and 'native_restart_from' not in p
        for path, digest in record['bindings'].items():
            assert sha(path) == digest, path
    assert run['library_sha256'] == baseline['library_sha256']
    original = Path(run['command'][run['command'].index('-i')+1])
    baseline_input = Path(baseline['command'][baseline['command'].index('-i')+1])
    text = original.read_text(); assert sha(original) == run['input_sha256']
    assert sha(baseline_input) == baseline['input_sha256']
    assert text.count('  checkpoint = true\n') == 1
    assert text.replace('  checkpoint = true\n', '') == baseline_input.read_text()
    assert 'restart_file_base' not in text
    gates = {}; markers = dict(mass='global_phase_mass_defects', admissibility='every_saved_state',
        mechanical='relative_work_gate', fluid='relative_chemical_mass_gate')
    for kind in ['overlap', 'input_control', 'transfer', 'mass', 'admissibility', 'mechanical', 'fluid']:
        path = E/(getattr(args, kind+'_gate')+'.json'); record = json.loads(path.read_text())
        assert record['passed'], kind
        for item, digest in record['bindings'].items():
            assert sha(item) == digest, item
        if kind == 'overlap':
            assert record['reference'] == args.source and record['case'] == args.reference
            assert record['absolute_gate'] == 5e-11
            assert record['maximum_absolute_field_difference'] < 5e-11
        elif kind == 'input_control':
            assert record['case'] == args.source and record['reference'] == args.reference
        else:
            assert record['case'] == args.source
            if kind != 'transfer':
                assert markers[kind] in record, kind
                if kind == 'admissibility':
                    assert record['every_saved_state']
                if kind in ['mechanical', 'fluid']:
                    assert record[markers[kind]] == 2e-6
            else:
                assert all(record[key] for key in ['exact_seed_required', 'exact_seed_passed',
                                                  'exact_boundary_required', 'exact_boundary_passed'])
                assert record['maximum_fixed_seed_damage_error'] == 0
                assert record['initial_and_first_step_boundary_displacement_maximum'] == 0
        gates[kind] = dict(receipt=str(path), sha256=sha(path))
    p = copy.deepcopy(run['parameters']); assert p['native_checkpoint_output']
    app = Path(p['app']).resolve()
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0') == run['library_sha256']
    cpdir = Path('build/reference-model')/(args.source+'_cp')
    meshes = sorted((int(q.name.split('-mesh')[0]), q) for q in cpdir.glob('*-mesh.cpa.gz'))
    assert meshes; step, mesh = meshes[-1]
    checkpoint = Path(str(mesh).removesuffix('-mesh.cpa.gz')).resolve()
    old_end = float(run['history'][-1]['time']); assert args.end > old_end
    assert step == len(run['history'])-1
    files = {str(q): sha(q) for q in cpdir.rglob('*') if q.is_file()}
    runtime = Path('.agent-runtime/reference-model')/args.name; runtime.mkdir(exist_ok=False)
    deck = runtime/'flow.i'
    deck.write_text(restart_input(text, mesh, checkpoint, old_end, args.end, False))
    p.update(name=args.name, start_time=old_end, end=args.end, native_restart_from=args.source,
        native_restart_receipt_sha256=sha(source), native_checkpoint_base=str(checkpoint),
        native_checkpoint_files_sha256=files, native_restart_required_gates=gates,
        serial_checkpoint_baseline_case=args.reference, serial_checkpoint_baseline_receipt_sha256=sha(reference),
        source_rank_control_diagnostic_only=p['rank_control_diagnostic_only'], rank_control_diagnostic_only=False,
        serial_baseline_adoption='Fresh serial family with passing output-pair and independent balances; earlier four-rank equivalence remains failed.',
        independent_new_trajectory_gates_required=True,
        mpi_entrypoint_source=str(Path(__file__).resolve()), mpi_entrypoint_sha256=sha(__file__))
    manifest = runtime/'input-control.json'
    paths = [source, reference, original, baseline_input, Path(__file__).with_name('continue_audited_compliant_water.py')]
    paths += [Path(v['receipt']) for v in gates.values()]
    manifest.write_text(json.dumps(dict(scope=__doc__, parameters=p, source_input_sha256=sha(original),
        deck_sha256=sha(deck), nonlinear_solve_requested=not args.input_only,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    p['serial_native_input_control_manifest'] = str(manifest)
    p['serial_native_input_control_manifest_sha256'] = sha(manifest)
    if args.input_only:
        print(manifest, flush=True)
        return
    mpi_case_runner.RANKS = 1
    mpi_case_runner.run(app, deck, Path('build/reference-model')/args.name, runtime, args.name, p)
    assert all(sha(path) == digest for path, digest in files.items())


if __name__ == '__main__':
    main()
