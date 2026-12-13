"""Verify the corrected constrained norm against analytical contact cases.

Exercise solved and frozen upper/lower roots, wrong signs, an interior defect,
an unbounded flow defect, primal infeasibility and a previous-value lower bound.
All expected norms follow from Q1 test integrals on the unit square.
"""
from pathlib import Path
import argparse
import json
import os
import re
import subprocess
import sys
import types

import numpy as np
from verify_kgd_bracket_prefix import sha
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mpi_case_runner as runner


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ranks', type=int, choices=[1, 2], required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E / (args.name + '.json')
    assert not output.exists()
    app = Path('.agent-runtime/lee-wheeler-extrapolated-momentum-cohort-r2/moose_app/four_phase_fracture-opt').resolve()
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    digest = sha(library)
    template = Path('.agent-runtime/reference-model/wilson-landis/LW-active-bound-convergence-control-r1-upper/control.i')
    before = template.read_text()
    # Failed outer iterations do not execute TIMESTEP_END postprocessors.
    # Measure the actual initial fields explicitly in rejected controls.
    before = before.replace('type = ElementAverageValue',
        "execute_on = 'INITIAL TIMESTEP_END'\n    type = ElementAverageValue")
    os.sched_setaffinity(0, {14, 15})
    os.nice(10)
    launcher = Path(sys.prefix) / 'bin/mpiexec'
    def launch(command, **kwargs):
        command[:] = ['/usr/bin/timeout', '60', str(launcher), '--bind-to', 'none', *command[1:]]
        return subprocess.Popen(command, **kwargs)
    runner.RANKS = args.ranks
    runner.subprocess = types.SimpleNamespace(Popen=launch, STDOUT=subprocess.STDOUT)
    cases = [
        ('solved-upper', 'd-2', .4, 0., True, True, 1., None, False),
        ('solved-lower', 'd+1', .4, 0., True, True, 0., None, False),
        ('frozen-upper', 'd-2', 1., .3, False, True, 1., 0., False),
        ('frozen-lower', 'd+1', 0., .3, False, True, 0., 0., False),
        ('wrong-upper-sign', 'd+1', 1., .3, False, False, 1., 2., False),
        ('wrong-lower-sign', 'd-2', 0., .3, False, False, 0., -2., False),
        ('interior-defect', 'd-0.25', .5, .3, False, False, .5, .25, False),
        ('interior-root', 'd-0.5', .5, .3, False, True, .5, 0., False),
        ('unbounded-flow-defect', 'd-2', 1., .4, False, False, 1., 0., False),
        ('primal-defect', 'd-2', 1.01, .3, False, False, 1.01, 0., False),
        ('previous-value-lower', 'd+1', .6, .3, False, True, .6, 0., True),
    ]
    paths = [Path(__file__), app, library, template]
    records = []
    force_factor = .5 if args.ranks == 1 else np.sqrt(3 / 16)
    vertices = 4 if args.ranks == 1 else 6
    for label, force, initial, p_initial, solve, should_accept, d_expected, defect, old_bound in cases:
        case = args.name + '-' + label
        root = Path('.agent-runtime/reference-model/wilson-landis') / case
        root.mkdir(exist_ok=False)
        deck = root / 'control.i'
        text = before.replace('expression = d-2', 'expression = ' + force)
        text = text.replace('initial_condition = 0.4', 'initial_condition = ' + repr(initial))
        text = text.replace('    solver_sys = flow\n',
            '    solver_sys = flow\n    initial_condition = ' + repr(p_initial) + '\n', 1)
        text = text.replace('  nx = 1', '  nx = ' + str(args.ranks))
        if not solve:
            text = text.replace('[Problem]\n', '[Problem]\n  solve = false\n', 1)
        if old_bound:
            lower = re.search(r'^  \[lower\]\n.*?^  \[\]\n', text, re.M | re.S)[0]
            changed = lower.replace('ConstantBounds', 'VariableOldValueBounds').replace('    bound_value = 0\n', '')
            text = text.replace(lower, changed, 1)
        deck.write_text(text)
        try:
            runner.run(app, deck, root / 'result', root, case,
                dict(app=str(app), stage='analytical constrained-norm diagnostic',
                     mpi_entrypoint_source=str(Path(__file__))))
        except RuntimeError:
            pass
        receipt = E / (case + '.json')
        run = json.loads(receipt.read_text())
        log = root / (case + '.log')
        content = log.read_text()
        norms = [float(v) for v in re.findall(r'LW candidate combined residual = (\S+)', content)]
        accepted = run['exit_code'] == 0 and len(run['history']) == 2
        observed_d = float(run['history'][-1]['d_mean']) if run['history'] else None
        expected_norm = None
        if not solve:
            expected_norm = abs(defect) * force_factor
            if label == 'unbounded-flow-defect':
                expected_norm = .1 * force_factor
            if label == 'primal-defect':
                expected_norm = .01 * np.sqrt(vertices)
        norm_matches = bool(norms) and (expected_norm is None or abs(norms[-1] - expected_norm) < 5e-7)
        valid = (run['all_ranks_library_verified'] and accepted == should_accept and norm_matches and
                 observed_d is not None and abs(observed_d - d_expected) < 1e-12)
        records.append(dict(label=label, expected_acceptance=should_accept, accepted=accepted,
            exit_code=run['exit_code'], ranks_verified=run['all_ranks_library_verified'],
            observed_d=observed_d, expected_d=d_expected, expected_norm=expected_norm,
            observed_norm=norms[-1] if norms else None, passed=valid))
        paths += [receipt, deck, log]
    assert sha(library) == digest
    passed = all(r['passed'] for r in records)
    output.write_text(json.dumps(dict(scope=__doc__, passed=passed, records=records,
        mpi_ranks=args.ranks, library_sha256=digest,
        norm_print_roundoff_gate=5e-7, physical_fracture_validation=False,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(output, passed, records, flush=True)
    assert passed


if __name__ == '__main__':
    main()
