"""Verify recovery appends an unsolved diagnostic timestep to a preseeded Exodus file.

The nonlinear solve is disabled for this I/O-only control. Its timing is not
a parallel performance measurement. The original native rank guard stays on.
"""
from pathlib import Path
import copy
import json
import os
import re
import shutil
import subprocess
import sys
import types

import numpy as np
from netCDF4 import Dataset, chartostring
from compare_joint_startup_scales import section
from verify_kgd_bracket_prefix import checked, sha
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mpi_case_runner as runner


def main():
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    name = 'KGD-four-rank-recovery-append-control-r2'
    source_case = 'KGD-fine-saved-state-replay-n4-r3'
    source_path = E / (source_case + '.json')
    source = checked(source_path)
    qualification_path = E / 'KGD-field-based-four-rank-conversion-qualified-r1.json'
    qualification = checked(qualification_path)
    assert qualification['passed']
    source_field = B / (source_case + '.e')
    with Dataset(source_field) as f:
        count = len(f['time_whole'])
        end = float(f['time_whole'][-1])
    original = Path('.agent-runtime/reference-model/wilson-landis/KGD-fine-four-rank-overlap-to0p232743-r1/flow.i')
    before = original.read_text()
    text = re.sub(r'^  end_time = .*$', '  end_time = ' + repr(end + 20000.0), before, flags=re.M)
    problem = section(text, 'Problem')
    text = text.replace(problem, problem[:-3] + '  solve = false\n[]\n')
    output_block = '[Outputs]\n  exodus = true\n  csv = false\n  checkpoint = false\n[]\n'
    text = text.replace(section(text, 'Outputs'), output_block)
    for title in ['Materials', 'Kernels', 'DGKernels', 'BCs', 'Bounds', 'ScalarKernels',
                  'DiracKernels', 'UserObjects', 'Dampers']:
        assert section(text, title) == section(before, title)
    root = Path('.agent-runtime/reference-model/wilson-landis') / name
    root.mkdir(exist_ok=False)
    deck = root / 'flow.i'
    deck.write_text(text)
    target = B / (name + '.e')
    assert not target.exists()
    shutil.copy2(source_field, target)
    assert sha(target) == sha(source_field)
    app = Path('moose_app/four_phase_fracture-opt').resolve()
    p = copy.deepcopy(source['parameters'])
    p.update(name=name, app=str(app), stage='output_append_unsolved_control', end=end + 20000.0,
        native_checkpoint_recovery_used=True, fresh_Exodus_initialization=False,
        new_physical_prediction=False, preseed_exodus_source=str(source_field))
    real_popen = subprocess.Popen

    def launch(command, **kwargs):
        command += ['--recover', qualification['native_checkpoint_path']]
        command[:] = ['/usr/bin/timeout', '--signal=TERM', '--kill-after=10s', '300',
            str(Path(sys.prefix) / 'bin/mpiexec'), '--bind-to', 'none', '--oversubscribe', *command[1:]]
        kwargs['start_new_session'] = True
        return real_popen(command, **kwargs)

    runner.RANKS = 4
    runner.subprocess = types.SimpleNamespace(Popen=launch, STDOUT=subprocess.STDOUT)
    os.sched_setaffinity(0, {0, 1, 5, 7})
    result = runner.run(app, deck, B / name, root, name, p)
    records, prefix, scalars = [], [], []
    with Dataset(source_field) as a, Dataset(target) as b:
        assert set(a.variables) == set(b.variables)
        assert len(b['time_whole']) > count
        assert np.all(b['time_whole'][count:] == end + 20000.0)
        for key, variable in a.variables.items():
            if 'time_step' not in variable.dimensions:
                continue
            prefix.append(dict(variable=key,
                exact=bool(np.ma.allequal(variable[:], b[key][:count]))))
            if key == 'time_whole':
                continue
            if key == 'vals_glo_var':
                names = list(chartostring(a['name_glo_var'][:]))
                for i, label in enumerate(names):
                    if label == 'pressure_gauge' or re.fullmatch(r'amplitudes_\d+', str(label)):
                        scalars.append(dict(name=str(label), exact=bool(variable[-1, i] == b[key][-1, i])))
            else:
                records.append(dict(variable=key, exact=bool(np.ma.allequal(variable[-1], b[key][-1]))))
    log = root / (name + '.log')
    no_solve = 'Nonlinear |R|' not in log.read_text()
    passed = no_solve and all(r['exact'] for r in records + prefix + scalars)
    output = E / (name + '-assessment.json')
    paths = [Path(__file__), source_path, qualification_path, source_field, original, deck,
        target, log, E / (name + '.json'), Path('.agent-runtime/moose/framework/src/outputs/Exodus.C')]
    output.write_text(json.dumps(dict(scope=__doc__, passed=passed, no_equilibrium_solve_performed=no_solve, diagnostic_time_only_advanced=True,
        inherited_output_prefix_exact=all(r['exact'] for r in prefix),
        endpoint_fields_and_scalars_exact=all(r['exact'] for r in records + scalars),
        prefix_records=prefix, field_records=records, scalar_records=scalars,
        all_four_ranks_canonical_library_verified=result['all_ranks_library_verified'],
        physical_prediction_qualified=False,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(output, passed, flush=True)
    assert passed


if __name__ == '__main__':
    main()
