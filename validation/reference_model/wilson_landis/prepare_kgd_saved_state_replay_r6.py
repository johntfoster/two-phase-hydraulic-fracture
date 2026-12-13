"""Prepare an adjacent accepted-step replay for field-based MPI conversion.

The known target supplies a Newton guess only. Original residuals, physical
audits and native readback remain required; this creates no new prediction.
"""
from pathlib import Path
import argparse
import copy
import json
import re
import subprocess
import sys

from netCDF4 import Dataset
from compare_joint_startup_scales import section
from prepare_kgd_exodus_initialization_r4 import blocks
from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--name', required=True)
    parser.add_argument('--index', type=int, default=-2)
    parser.add_argument('--app', required=True)
    parser.add_argument('--ranks', type=int, required=True)
    parser.add_argument('--cpus', type=int, nargs='+', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    base_name = args.name + '-initial-fields'
    helper = Path(__file__).with_name('prepare_kgd_exodus_initialization_r4.py')
    subprocess.run([sys.executable, str(helper), args.source, '--name', base_name,
        '--index', str(args.index), '--ranks', str(args.ranks), '--cpus',
        *map(str, args.cpus)], check=True)
    base_path = E / (base_name + '-input.json')
    base = checked(base_path)
    field = B / (args.source + '.e')
    with Dataset(field) as dataset:
        index = base['selected_source_index']
        assert index + 1 < len(dataset['time_whole'])
        start = float(dataset['time_whole'][index])
        end = float(dataset['time_whole'][index + 1])
    before = Path(base['deck']).read_text()
    executioner = section(before, 'Executioner')
    changed = executioner.replace('  num_steps = 0\n', '  num_steps = 1\n')
    changed, count = re.subn(r'^  end_time = .*$', '  end_time = ' + repr(end), changed, flags=re.M)
    assert count == 1
    dtmax = float(re.search(r'^  dtmax = (.*)$', executioner, re.M)[1])
    dt = min(end - start, dtmax)
    assert abs(start + dt - end) < 1e-9
    changed = re.sub(r'^    dt = .*$', '    dt = ' + repr(dt), changed, flags=re.M)
    changed = changed.replace('    reset_dt = false', '    reset_dt = true')
    predictor = ('type = KGDSavedStatePredictor\n'
        '    source_exodus = ' + str(field.resolve()) + '\n'
        '    source_timestep = ' + str(index + 2))
    if 'type = SimplePredictor' in changed:
        changed = changed.replace('type = SimplePredictor', predictor)
    else:
        assert '[Predictor]' not in changed
        changed = changed[:-3] + '  [Predictor]\n    ' + predictor + '\n    scale = 1\n  []\n[]\n'
    text = before.replace(executioner, changed)
    for title in ['Materials', 'Kernels', 'DGKernels', 'BCs', 'Bounds',
                  'ScalarKernels', 'DiracKernels', 'UserObjects', 'AuxKernels',
                  'Functions', 'Postprocessors', 'Dampers', 'Outputs']:
        assert section(text, title) == section(before, title), title
    # Preserve the imported qualified guess on strongly constrained flux DOFs.
    # The Dirichlet residual and value remain unchanged; only presetting differs.
    for name,variable in [('qx_symmetry','qx'),('qy_symmetry','qy')]:
        block=blocks(text,'BCs')[name]
        assert 'type = DirichletBC' in block and 'value = 0' in block
        assert 'preset =' not in block
        replacement=block.replace('    variable = '+variable+'\n','    variable = '+variable+'\n    preset = false\n')
        assert replacement!=block;text=text.replace(block,replacement)
    assert section(text,'BCs').replace('    preset = false\n','')==section(before,'BCs')
    root = Path('.agent-runtime/reference-model/wilson-landis') / args.name
    root.mkdir(exist_ok=False)
    deck = root / 'flow.i'
    deck.write_text(text)
    output = E / (args.name + '-input.json')
    assert not output.exists()
    p = copy.deepcopy(base['parameters'])
    p.update(name=args.name, stage='known_accepted_step_replay', app=str(Path(args.app).resolve()),
        start=start, end=end, zero_new_advances_required=False,
        known_target_guess_only=True, new_physical_prediction=False,
        preserve_qualified_dirichlet_guess_roundoff=True, boundary_residuals_unchanged=True)
    paths = [Path(__file__), helper, base_path, deck, field,
        Path('validation/kgd_saved_state_replay_traceability_r3.yml'),
        E / 'KGD-saved-state-replay-source-r2.json']
    output.write_text(json.dumps(dict(scope=__doc__, input_prepared=True,
        parameters=p, deck=str(deck), source_case=args.source,
        initial_index=index, target_index=index + 1, target_time=end, cpus=args.cpus,
        target_MPI_ranks=args.ranks, source_MPI_ranks=base['source_MPI_ranks'],
        original_nonlinear_and_physical_tolerances_unchanged=True,
        material_and_spatial_operators_unchanged=True,
        Dirichlet_preset_only_changes_guess_not_residual=True,
        physical_replay_qualified=False, native_rank_count_guard_changed=False,
        bindings={str(path): sha(path) for path in paths}), indent=2) + '\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
