"""Diagnose the stopped fine physical-water preparation near its plateau.

Reuse the qualified delayed probe in the maintained app. Verify byte identity
of the static material and residual sources against the original app. Keep
physical inputs and stopping tolerances; terminate intentionally after the
sixth Jacobian's directional measurements, without qualifying equilibrium.
"""
from pathlib import Path
import argparse
import copy
import json
import os
import resource
import subprocess
import sys
import types

sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from mpi_case_runner import sha
import mpi_case_runner as runner
from wilson_landis.verify_kgd_bracket_prefix import checked
from wilson_landis.compare_joint_startup_scales import section
from wilson_landis.recover_late_jacobian_log import recover


NAME = 'moving-water-normal8-late-tangent-r1'
E = Path('validation/evidence/reference-model')
ROOT = Path('.agent-runtime/reference-model') / NAME
INPUT = E / (NAME + '-input.json')
APP = Path('.agent-runtime/maintained-pressure-work-source-r1/moose_app/four_phase_fracture-opt').resolve()


def prepare():
    assert not ROOT.exists() and not INPUT.exists()
    source_name = 'moving-water-normal8-candidate-traction-free-preparation-r1-prepare'
    source_path = E / (source_name + '.json')
    source = checked(source_path)
    assert source['exit_code'] != 0 and source['all_ranks_library_verified']
    assert source['parameters']['stage'] == 'mechanical_preparation'
    source_app = Path(source['parameters']['app']).resolve()
    assert sha(source_app.parent / 'lib/libfour_phase_fracture-opt.so.0') == source['library_sha256']
    assert sha(APP.parent / 'lib/libfour_phase_fracture-opt.so.0') == '7b03500cb7c2d47735d00dfd4fcc9cdd071a0df74a9da42f5d70879f56bc67af'
    paths = [Path(__file__), source_path,
             Path('validation/localwell_static_late_tangent_traceability.yml')]
    consumers = [('materials', 'ADReferenceDamageEnergy'), ('kernels', 'ADFractureMixtureMomentum'),
                 ('kernels', 'ADFractureWeakBalance'), ('problems', 'FractureProblem'),
                 ('base', 'FourPhaseFractureApp')]
    matched = []
    for directory, name in consumers:
        for prefix, suffix in [('src', '.C'), ('include', '.h')]:
            relative = Path(prefix) / directory / (name + suffix)
            a, b = source_app.parent / relative, APP.parent / relative
            assert a.read_bytes() == b.read_bytes(), str(relative)
            paths += [a, b]
            matched.append(str(relative))
    relative = Path('include/utils/ReferenceDamageConstitutive.h')
    assert (source_app.parent / relative).read_bytes() == (APP.parent / relative).read_bytes()
    paths += [source_app.parent / relative, APP.parent / relative]
    qualification = E / 'bounded-late-jacobian-known-states-r2.json'
    assert checked(qualification)['passed']
    paths.append(qualification)
    for prefix, suffix in [('src', '.C'), ('include', '.h')]:
        relative = Path(prefix) / 'problems' / ('FractureBoundedLateJacobianProbeProblem' + suffix)
        old = Path('.agent-runtime/bounded-late-jacobian-cohort-r1/moose_app') / relative
        new = APP.parent / relative
        assert old.read_bytes() == new.read_bytes()
        paths += [old, new]
    original = Path(source['command'][source['command'].index('-i') + 1])
    assert sha(original) == source['input_sha256']
    before = original.read_text()
    ROOT.mkdir()
    problem = section(before, 'Problem')
    assert problem.count('type = FractureProblem') == 1
    changed = problem.replace('type = FractureProblem', 'type = FractureBoundedLateJacobianProbeProblem')
    extra = ("  probe_variables = 'ux uy d'\n  probe_bounded_variables = d\n"
             "  probe_steps = '1e-7 1e-9 1e-11 1e-13'\n  probe_row_blocks = true\n"
             '  probe_jacobian_number = 6\n  probe_direction_output = ' +
             str((ROOT / 'direction').resolve()) + '\n')
    changed = changed[:-3] + extra + '[]\n'
    text = before.replace(problem, changed, 1)
    names = "  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'"
    values = "  petsc_options_value = 'vinewtonrsls preonly lu mumps'"
    assert text.count(names) == text.count(values) == 1
    monitor = 'ascii:' + str((ROOT / 'nonlinear-solution.m').resolve()) + ':ascii_matlab'
    text = text.replace(names, names[:-1] + " -snes_monitor_solution'", 1)
    text = text.replace(values, values[:-1] + ' ' + monitor + "'", 1)
    text += '\n[Debug]\n  show_var_residual_norms = true\n[]\n'
    for title in ['Mesh', 'Variables', 'AuxVariables', 'ICs', 'Materials', 'Kernels',
                  'BCs', 'Bounds', 'UserObjects', 'Functions', 'Outputs', 'Postprocessors']:
        assert section(text, title) == section(before, title), title
    restored = text.replace(changed, problem).replace(names[:-1] + " -snes_monitor_solution'", names)
    restored = restored.replace(values[:-1] + ' ' + monitor + "'", values)
    assert restored.removesuffix('\n[Debug]\n  show_var_residual_norms = true\n[]\n') == before
    deck = ROOT / 'probe.i'
    deck.write_text(text)
    parameters = copy.deepcopy(source['parameters'])
    parameters.update(name=NAME, app=str(APP), stage='mechanical_preparation_diagnostic',
        diagnostic_only=True, numerical_equations_changed=False,
        source_case=source_name, physical_equilibrium_qualified=False,
        physical_case_manifest=str(INPUT), mpi_entrypoint_source=str(Path(__file__)),
        wall_seconds=1800, address_space_GiB_per_process=8)
    paths += [original, deck, APP, APP.parent / 'lib/libfour_phase_fracture-opt.so.0']
    INPUT.write_text(json.dumps(dict(scope=__doc__, input_prepared=True,
        application_executed=False, parameters=parameters, deck=str(deck),
        source=source_name, static_source_files_byte_identical=matched,
        probe_source_matches_qualified_source=True,
        permitted_input_changes=['Problem diagnostic', 'PETSc solution monitor', 'Debug residual printing'],
        hypotheses=dict(tangent='Persistent action discrepancy above arithmetic noise',
            branch='Step refinement reduces the discrepancy',
            globalization='Accurate local actions despite failed descent'),
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(INPUT, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--prepare-only', action='store_true')
    mode.add_argument('--check-input', action='store_true')
    mode.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    if args.prepare_only:
        prepare()
        return
    config = checked(INPUT)
    deck = Path(config['deck'])
    syntax = E / (NAME + '-syntax-r1.json')
    if args.check_input:
        assert not syntax.exists()
        log = ROOT / 'check-input.log'
        with log.open('x') as stream:
            run = subprocess.run([str(APP), '--n-threads=1', '-i', str(deck), '--check-input'],
                stdout=stream, stderr=subprocess.STDOUT, timeout=60,
                env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
        passed = run.returncode == 0 and 'Syntax OK' in log.read_text()
        syntax.write_text(json.dumps(dict(passed=passed, exit_code=run.returncode,
            application_solve_executed=False,
            bindings={str(p): sha(p) for p in [INPUT, deck, log, APP,
                APP.parent / 'lib/libfour_phase_fracture-opt.so.0']}), indent=2) + '\n')
        print(syntax, passed, flush=True)
        assert passed
        return
    assert checked(syntax)['passed']
    launcher = Path(sys.prefix) / 'bin/mpiexec'
    wrapper = Path(__file__).parent / 'wilson_landis/exec_with_rank_log.py'
    rank_folder = ROOT / 'rank-logs'
    def bounded():
        resource.setrlimit(resource.RLIMIT_AS, (8 * 1024**3, 8 * 1024**3))
        os.nice(10)
    def launch(command, **kwargs):
        assert command[0] == 'mpiexec'
        command[:] = ['/usr/bin/timeout', '--signal=TERM', '--kill-after=10s', '1800',
            str(launcher), '--bind-to', 'none', '-n', '4', sys.executable,
            str(wrapper), str(rank_folder.resolve()), *command[3:]]
        kwargs['preexec_fn'] = bounded
        return subprocess.Popen(command, **kwargs)
    os.sched_setaffinity(0, {0, 1, 4, 5})
    runner.RANKS = 4
    runner.subprocess = types.SimpleNamespace(Popen=launch, STDOUT=subprocess.STDOUT)
    parameters = config['parameters']
    try:
        runner.run(APP, deck, Path('build/reference-model') / NAME, ROOT, NAME, parameters)
    except RuntimeError:
        pass
    receipt = E / (NAME + '.json')
    result = checked(receipt)
    record = recover((rank_folder / 'rank0.log').read_text())
    expected = {(v, h) for v in ['ux', 'uy', 'd'] for h in [1e-7, 1e-9, 1e-11, 1e-13]}
    complete = (result['exit_code'] != 0 and result['exit_code'] != 124 and
        result['all_ranks_library_verified'] and record['completion_marker_present'] and
        record['trigger_calls'] == [6] and not record['missing_row_blocks'] and
        {(r['variable'], r['step']) for r in record['actions']} == expected and
        len(record['row_blocks']) == 36)
    output = E / (NAME + '-diagnostic-r1.json')
    assert not output.exists()
    paths = [Path(__file__), INPUT, syntax, receipt, wrapper,
             Path(__file__).parent / 'wilson_landis/recover_late_jacobian_log.py']
    paths += list(rank_folder.glob('rank*.log')) + list(ROOT.glob('direction.*.csv'))
    if (ROOT / 'nonlinear-solution.m').exists():
        paths.append(ROOT / 'nonlinear-solution.m')
    output.write_text(json.dumps(dict(scope=__doc__, diagnostic_completed=complete,
        exit_code=result['exit_code'], intentional_nonzero_exit_required=True,
        actions=record['actions'], row_blocks=record['row_blocks'], trigger_calls=record['trigger_calls'],
        physical_equilibrium_qualified=False, full_matrix_certified=False,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(output, complete, flush=True)
    assert complete


if __name__ == '__main__':
    main()
