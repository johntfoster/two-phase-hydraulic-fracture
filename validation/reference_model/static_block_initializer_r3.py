"""Build partial solves of the existing static equations, or their full polish.

Only the selected equation rows are solved in a partial stage; the other field
is held as an auxiliary field at the imported values. These stages are numerical
initializers, not physical histories or qualified full equilibria. The full
stage restores the original variables, rows, bounds and boundary conditions.
"""
from pathlib import Path
import argparse
import copy
import json
import os
import re
import resource
import signal
import subprocess
import sys
import time
import types

import mpi_case_runner as runner
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from verify_kgd_bracket_prefix import checked, sha
from compare_joint_startup_scales import section


def children(text, title):
    body = section(text, title)
    blocks = re.findall(r'^  \[([^\]\n]+)\]\n(.*?^  \[\]\n)', body, re.M | re.S)
    result = {name: '  [' + name + ']\n' + value for name, value in blocks}
    assert len(result) == len(blocks)
    return result


def grouped(title, blocks):
    return '[' + title + ']\n' + ''.join(blocks) + '[]\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', required=True)
    parser.add_argument('--guess', required=True)
    parser.add_argument('--block', choices=['damage', 'mechanics', 'full'], required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--cpus', type=int, nargs='+', required=True)
    parser.add_argument('--wall', type=int, required=True)
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--line-search', choices=['bt', 'secant'], default='bt')
    parser.add_argument('--snes-type', choices=['vinewtonrsls', 'vinewtonssls'], default='vinewtonrsls')
    args = parser.parse_args()
    assert len(set(args.cpus)) == len(args.cpus) and 0 < args.wall <= 2400
    E = Path('validation/evidence/reference-model')
    root = Path('.agent-runtime/reference-model') / args.name
    preflight = E / (args.name + '-input-r1.json')
    if not args.execute:
        assert not root.exists() and not preflight.exists()
        template_path = E / (args.config + '.json')
        template = checked(template_path)
        assert template['input_prepared'] and not template['application_executed']
        original = Path(template['deck'])
        assert sha(original) == template['deck_sha256']
        before = original.read_text()
        guess_path = E / (args.guess + '.json')
        guess = checked(guess_path)
        assert guess['exit_code'] == 0 and guess['all_ranks_library_verified']
        assert guess['parameters']['material'] == template['parameters']['material']
        guess_fields = Path('build/reference-model') / (args.guess + '.e')
        assert sha(guess_fields) == guess['bindings'][str(guess_fields)]
        text = before
        variables = children(before, 'Variables')
        auxiliary = children(before, 'AuxVariables')
        assert set(variables) == {'ux', 'uy', 'd'}
        held = {'mechanics': ['d'], 'damage': ['ux', 'uy'], 'full': []}[args.block]
        solved = [name for name in variables if name not in held]
        if held:
            text = text.replace(section(before, 'Variables'), grouped('Variables', [variables[v] for v in solved]))
            text = text.replace(section(before, 'AuxVariables'),
                grouped('AuxVariables', [*auxiliary.values(), *[variables[v] for v in held]]))
            kernels = children(before, 'Kernels')
            retained = [block for block in kernels.values()
                        if re.search(r'^    variable = (\w+)$', block, re.M)[1] in solved]
            assert len(retained) == len(solved)
            text = text.replace(section(before, 'Kernels'), grouped('Kernels', retained))
            bcs = children(before, 'BCs')
            retained = [block for block in bcs.values()
                        if re.search(r'^    variable = (\w+)$', block, re.M)[1] in solved]
            text = text.replace(section(before, 'BCs'), grouped('BCs', retained))
            if 'd' in held:
                text = text.replace(section(before, 'Bounds'), "[Bounds]\n  active = ''\n[]\n")
        objects = children(text, 'UserObjects')
        assert 'initial_guess' in objects
        old = objects['initial_guess']
        new = re.sub(r'^    mesh = .+$', '    mesh = ' + str(guess_fields.resolve()), old, flags=re.M)
        assert new != old or str(guess_fields.resolve()) in old
        text = text.replace(old, new)
        for title in ['Problem', 'Mesh', 'Materials', 'ICs', 'Executioner', 'Postprocessors', 'Outputs']:
            assert section(text, title) == section(before, title), title
        if args.block == 'full':
            assert text.replace(new, old) == before
        original_solver = "petsc_options_value = 'vinewtonrsls preonly lu mumps'"
        assert text.count(original_solver) == 1
        text = text.replace(original_solver, "petsc_options_value = '" + args.snes_type + " preonly lu mumps'")
        if args.line_search == 'secant':
            names = "petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'"
            values = "petsc_options_value = '" + args.snes_type + " preonly lu mumps'"
            assert text.count(names) == text.count(values) == 1
            text = text.replace(names, names[:-1] + " -snes_linesearch_type -snes_linesearch_atol -snes_linesearch_ltol -snes_linesearch_max_it -snes_linesearch_maxlambda'")
            text = text.replace(values, values[:-1] + " secant 0 1e-12 8 1'")
        app = Path(template['parameters']['app']).resolve()
        library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
        assert sha(library) == '7b03500cb7c2d47735d00dfd4fcc9cdd071a0df74a9da42f5d70879f56bc67af'
        root.mkdir()
        deck = root / 'prepare.i'
        deck.write_text(text)
        parameters = copy.deepcopy(template['parameters'])
        parameters.update(name=args.name, stage='mechanical_preparation' if args.block == 'full' else 'static_partial_block_initializer',
            preparation_initial_guess=args.guess,
            preparation_initial_guess_receipt_sha256=sha(guess_path),
            preparation_initial_guess_exodus_sha256=sha(guess_fields),
            mpi_entrypoint_source=str(Path(__file__).resolve()), mpi_entrypoint_sha256=sha(__file__),
            partial_block=args.block, solved_fields=solved, held_fields=held,
            snes_type=args.snes_type, line_search=args.line_search,
            only_solver_algorithm_changed=args.snes_type != 'vinewtonrsls' or args.line_search != 'bt',
            partial_stage_does_not_qualify_full_equilibrium=True,
            physical_opening_resolution_verified=False)
        paths = [Path(__file__), template_path, original, guess_path, guess_fields, deck, app, library]
        preflight.write_text(json.dumps(dict(scope=__doc__, input_prepared=True,
            application_executed=False, deck=str(deck), deck_sha256=sha(deck), parameters=parameters,
            config=args.config, guess=args.guess, block=args.block, cpus=args.cpus, wall=args.wall, snes_type=args.snes_type, line_search=args.line_search,
            original_material_geometry_and_nonlinear_equilibrium_tolerances_unchanged=True,
            initial_conditions_unchanged_except_import_source=True,
            original_monolithic_polish_required=True,
            bindings={str(path): sha(path) for path in paths}), indent=2) + '\n')
        print(preflight, flush=True)
        return
    config = checked(preflight)
    assert (config['config'], config['guess'], config['block'], config['cpus'], config['wall']) == (
        args.config, args.guess, args.block, args.cpus, args.wall)
    assert config['snes_type'] == args.snes_type and config['line_search'] == args.line_search
    assert not (E / (args.name + '.json')).exists()
    app = Path(config['parameters']['app'])
    os.sched_setaffinity(0, set(args.cpus))
    os.nice(10)
    syntax = root / 'syntax.log'
    with syntax.open('x') as stream:
        check = subprocess.run([str(app), '--n-threads=1', '-i', config['deck'], '--check-input'],
            stdout=stream, stderr=subprocess.STDOUT, timeout=90,
            env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
    assert check.returncode == 0 and 'Syntax OK' in syntax.read_text()
    launcher = Path(sys.prefix) / 'bin/mpiexec'
    real_popen = subprocess.Popen

    def limit():
        resource.setrlimit(resource.RLIMIT_AS, (8 * 1024**3, 8 * 1024**3))

    def launch(command, **kwargs):
        assert command[0] == 'mpiexec'
        command[:] = ['/usr/bin/timeout', '--signal=TERM', '--kill-after=10s', str(args.wall),
                      str(launcher), '--bind-to', 'none', *command[1:]]
        kwargs.update(preexec_fn=limit, start_new_session=True,
                      env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
        child = real_popen(command, **kwargs)

        class Watched:
            last_check = 0.
            stopped_at = None

            def __getattr__(self, key):
                return getattr(child, key)

            def poll(self):
                code = child.poll()
                if code is not None:
                    return code
                now = time.monotonic()
                if now - self.last_check < 1:
                    return None
                self.last_check = now
                rss = 0
                for pid in runner.descendants(child.pid):
                    try:
                        rows = Path('/proc', str(pid), 'status').read_text().splitlines()
                        rss += next(int(row.split()[1]) * 1024 for row in rows if row.startswith('VmRSS:'))
                    except (FileNotFoundError, ProcessLookupError, StopIteration):
                        pass
                available = next(int(row.split()[1]) * 1024 for row in Path('/proc/meminfo').read_text().splitlines() if row.startswith('MemAvailable:'))
                if self.stopped_at is None and (rss > 24 * 1024**3 or available < 6 * 1024**3):
                    self.stopped_at = now
                    (root / 'resource-stop.json').write_text(json.dumps(dict(aggregate_RSS=rss, MemAvailable=available)) + '\n')
                    try:
                        os.killpg(child.pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
                if self.stopped_at is not None and now - self.stopped_at > 10:
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                return child.poll()

        return Watched()

    runner.RANKS = len(args.cpus)
    runner.subprocess = types.SimpleNamespace(Popen=launch, STDOUT=subprocess.STDOUT)
    runner.run(app, Path(config['deck']), Path('build/reference-model') / args.name,
               root, args.name, config['parameters'])


if __name__ == '__main__':
    main()
